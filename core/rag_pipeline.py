import uuid
import lancedb
from pathlib import Path
from collections import defaultdict
from transformers import pipeline
import torch
import glob
import os
import re
import hashlib
import pandas 
import pickle

from langchain.docstore.document import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.vectorstores import LanceDB
from langchain.retrievers import BM25Retriever, EnsembleRetriever
from langchain.embeddings import HuggingFaceEmbeddings
from langchain_community.llms import HuggingFacePipeline
from langchain.text_splitter import RecursiveCharacterTextSplitter
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline

from core.config import settings
from utils.helpers import rerank
from utils.helpers import jaccard_similarity, semantic_relevance, combined_relevance
import logging
import sys
import threading

from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed


logger = logging.getLogger(__name__)

def build_vector(doc, embedder, i, total):
    thread_name = threading.current_thread().name
    logger.info(f"[{thread_name}] --indexing  {doc.metadata.get('source', 'Unknown')}   percentage = {i*100/total:.2f}%")
    return {
        "id": str(uuid.uuid4()),
        "text": doc.page_content,
        "vector": embedder.embed_query(doc.page_content),
        "source": doc.metadata.get("source", "Unknown"),
        "metadata": {"source": doc.metadata.get("source", "Unknown")},
    }

def index_documents_parallel_cpu(documents, embedder, max_workers=settings.WORKER):
    vectors = []
    total = len(documents)
    completed = 0
    logger.info("---begin index in parallel----")

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(build_vector, doc, embedder, i, total) 
                   for i, doc in enumerate(documents, start=1)]

        for future in as_completed(futures):
            vectors.append(future.result())
            completed += 1
            percent = (completed / total) * 100

            print(f"\rProgress: {completed}/{total} ({percent:.2f}%)", end="", flush=True)
            
            if completed % 10 == 0 or completed == total:
                logger.info(f"Progress: {completed}/{total} ({percent:.2f}%)")

    print("\nIndexing complete ")
    logger.info("Indexing complete ")
    return vectors

class RAGPipeline:
     
    def __init__(self):
        matches = glob.glob(os.path.join(settings.LANCEDB_PATH, "docs*"))
        



    def _index_data_to_vector(self):
        db = lancedb.connect(settings.LANCEDB_PATH)
        embedder = HuggingFaceEmbeddings(model_name=settings.EMBEDDING_MODEL)
        if "docs" in db.table_names():
            table = db.open_table("docs")
        else:
            # 1. Load documents
            raw_documents = self._load_documents(settings.DATADIR)

            # 2. Split
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=500,
                chunk_overlap=64,
                separators=["\n\n", "\n", ".", " "]
            )

            documents = splitter.split_documents(raw_documents)
            with open(f"{settings.DATADIR}/all_docs.pkl", "wb") as f:
                pickle.dump(raw_documents, f)

            # 3. BM25 retriever

            bm25 = BM25Retriever.from_documents(documents)
            bm25.k = 3

            # --- save ---
            with open(f"{settings.DATADIR}/bm25.pkl", "wb") as f:
                pickle.dump(bm25, f)

            # 4. Dense retriever (LanceDB)
            
            db = lancedb.connect(settings.LANCEDB_PATH)
            vectors = []
            logger.info("----begin index each document -----")

            vectors = index_documents_parallel_cpu(documents, embedder, settings.WORKER )
            
            table = db.create_table("docs", data=vectors, mode="overwrite")

    def _index_retriever(self):
        db = lancedb.connect(settings.LANCEDB_PATH)
        embedder = HuggingFaceEmbeddings(model_name=settings.EMBEDDING_MODEL)
        table = db.open_table("docs")
        
        vector_retriever = LanceDB(table=table, embedding=embedder).as_retriever(search_kwargs={"k": 3})
        with open(f"{settings.DATADIR}/bm25.pkl", "rb")  as f:
            bm25 = pickle.load(f)

        # 5. Ensemble retriever
        self.retriever = EnsembleRetriever(
            retrievers=[bm25, vector_retriever],
            weights=[0.5, 0.5]
        )

        # 6. Lightweight LLM
        tokenizer = AutoTokenizer.from_pretrained(settings.LLM_MODEL)
        model = AutoModelForSeq2SeqLM.from_pretrained(settings.LLM_MODEL)
        llm_pipe = pipeline(
            "text2text-generation",
            model=model,
            tokenizer=tokenizer,
            device=torch.device("cpu"),
            max_new_tokens=256,
            clean_up_tokenization_spaces=True
        )
        self.llm = HuggingFacePipeline(pipeline=llm_pipe)  



    def _index_one(self, file_path):
        db = lancedb.connect(settings.LANCEDB_PATH)

        if "docs" in db.table_names():
            table = db.open_table("docs")
        else:
            table = db.create_table("docs", data=[], mode="overwrite")
        
        # Load new docs
        logger.info(f"----Starting to index the file uploaded:{file_path}")
        raw_document = self._load_document(settings.DATADIR, file_path)

        with open(f"{settings.DATADIR}/all_docs.pkl", "rb") as f:
            raw_documents = pickle.load(f)

        

        
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=64,
            separators=["\n\n", "\n", ".", " "]
        )
        raw_document = splitter.split_documents(raw_document)

        # Add new documents
        raw_documents.extend(raw_document)

        embedder = HuggingFaceEmbeddings(model_name=settings.EMBEDDING_MODEL)

        def file_hash(path):
            with open(path, "rb") as f:
                return hashlib.md5(f.read()).hexdigest()

        vectors = index_documents_parallel_cpu(raw_document, embedder, settings.WORKER )


        if len(vectors) > 0:
            table.add(vectors)
            logger.info(f" Added {len(vectors)} new docs")
        else:
            logger.info(" No new docs to index")


        table = db.open_table("docs")




        # update retriever
        vector_retriever = LanceDB(table=table, embedding=embedder).as_retriever(search_kwargs={"k": 3})
        bm25 = BM25Retriever.from_documents(raw_documents)
        bm25.k = 3


        # 5. Ensemble retriever
        self.retriever = EnsembleRetriever(
            retrievers=[bm25, vector_retriever],
            weights=[0.5, 0.5]
        )
        logger.info(f"----Done indexing single file uploaded : {file_path}")

    def _load_document(self,directory_path, file_p: str):
        docs = []
        for file_path in Path(directory_path).rglob("*"):
            if str(file_path) == str(file_p):
                ext = file_path.suffix.lower()
                if ext == ".pdf":
                    loader = PyPDFLoader(str(file_path))
                    for d in loader.load_and_split():
                        d.metadata["source"] = str(file_path)
                        docs.append(d)
                elif ext in [".txt", ".md"]:
                    loader = TextLoader(str(file_path), encoding="utf-8")
                    for d in loader.load():
                        d.metadata["source"] = str(file_path)
                        docs.append(Document(page_content=d.page_content, metadata=d.metadata))
        return docs

    def _load_documents(self, directory_path: str):
        docs = []
        for file_path in Path(directory_path).rglob("*"):
            ext = file_path.suffix.lower()
            if ext == ".pdf":
                loader = PyPDFLoader(str(file_path))
                for d in loader.load_and_split():
                    d.metadata["source"] = str(file_path)
                    docs.append(d)
            elif ext in [".txt", ".md"]:
                loader = TextLoader(str(file_path), encoding="utf-8")
                for d in loader.load():
                    d.metadata["source"] = str(file_path)
                    docs.append(Document(page_content=d.page_content, metadata=d.metadata))
        return docs

    def clean_text(self, text: str) -> str:
        return text.encode("utf-8", "ignore").decode("utf-8").replace("\x00", "").strip()



    def query(self, query: str) -> dict:
        retrieved_docs = self.retriever.get_relevant_documents(query)
        reranked_docs = rerank(query, retrieved_docs)

        if not reranked_docs:
            return {"answer": "No source found", "sources": []}

        # Group by source
        source_contents = defaultdict(list)
        for doc in reranked_docs:
            source_contents[doc.metadata.get("source", "No source")].append(doc.page_content)

        
        # Build context
        context_blocks = []
        for source, chunks in source_contents.items():
            merged_text = "\n".join(chunks)
            context_blocks.append(f"Source: {source}\n   {merged_text}")
        context = "\n\n".join(context_blocks)

        if isinstance(context, list):
            context = "\n\n".join(
                f"Source: {c.get('source', '')}\nContent: {self.clean_text(c.get('content', ''))}"
                for c in context
            )
        else:
            context = self.clean_text(str(context))
        
        prompt = f"""

            You are a helpful assistant. Use ONLY the provided sources to answer the question.

            For each source:

            - Summarize the relevant information from the sources in 2 or 3 sentences.

            Then:

            - Provide a final synthesized answer combining the key points.

            Please rewrite it as normal readable English sentences, but not some bad formatted sentences.

            if no source is found, just say No source found

            Sources:

            {context}

            Question: {query}
        """


        result = self.llm.invoke(prompt)
        tokenizer = AutoTokenizer.from_pretrained(settings.LLM_MODEL)
        if isinstance(result, dict) and "generated_text" in result:
            raw_text = result["generated_text"]
        elif isinstance(result, list) and "generated_text" in result[0]:
            raw_text = result[0]["generated_text"]
        else:
            raw_text = str(result)
        logger.info(raw_text)

        model = AutoModelForSeq2SeqLM.from_pretrained(settings.LLM_MODEL)
        pipe = pipeline("text2text-generation", model=model, tokenizer=tokenizer, device=-1, max_new_tokens=256)



        # Re-tokenize and decode to fix spacing
        answer = tokenizer.decode(
            tokenizer.encode(raw_text, add_special_tokens=False),
            skip_special_tokens=True,
            clean_up_tokenization_spaces=True
        )

        return {
            "answer": answer,
            "sources": [{
                "source": s, 
                "content": c,
                "lexical_relevance":  jaccard_similarity(query, c[0]), 
                "semantic_relevance": semantic_relevance(query, c[0]),
                "overall_relevance": combined_relevance(query, c[0], alpha=0.5),
                } for s, c in source_contents.items()
            if s != "No source"]
        }
