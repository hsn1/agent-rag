import os
import time

from fastapi import  APIRouter, UploadFile, File, HTTPException, Depends
from api.models import QueryRequest, QueryResponse
from core.rag_pipeline import RAGPipeline
from core.config import settings
from db.db import User, Base, engine, SessionLocal
from pydantic import BaseModel

import concurrent.futures
import threading
from core.rag_pipeline import RAGPipeline


from db.security import get_current_user, hash_password
import shutil
from core.logging_conf import setup_logging


setup_logging()

import logging
logger = logging.getLogger(__name__)

router = APIRouter()


executor = concurrent.futures.ThreadPoolExecutor(max_workers=1)
pipeline_instance = None
pipeline_lock = threading.Lock()

def run_indexing():
    global pipeline_instance
    pipeline = RAGPipeline()
    pipeline._index_data_to_vector()
    pipeline._index_retriever()
    with pipeline_lock:
        pipeline_instance = pipeline
    logger.info("-------- Pipeline is ready and stored in memory.--------- ")

 


@router.on_event("startup")
def init_all():
    #run indexation in background
    logger.info("--------- Begin running indexation in background.-------  ")
    executor.submit(run_indexing)  
    # Create an admin if not exists
    db = SessionLocal()
    if not db.query(User).filter(User.username == "admin").first():
        admin = User(username="admin", hashed_password=hash_password("secret123"))
        db.add(admin)
        db.commit()
    db.close()

MAX_QUERY_LENGTH = settings.MAX_QUERY_LENGTH
MAX_FILE_SIZE = settings.MAX_FILE_SIZE
ALLOWED_EXTENSIONS = settings.ALLOWED_EXTENSIONS






@router.post("/query", response_model=QueryResponse)
def query_rag(request: QueryRequest, current_user: User = Depends(get_current_user)):
    with pipeline_lock:
        if pipeline_instance is None:
            return {"error": "Pipeline not ready yet"}
        query_text = request.query.strip()

        logger.info(f"Starting to query : {query_text}")
        # Check not empty
        if not query_text:
            raise HTTPException(status_code=400, detail="Query cannot be empty")

        # Check length limit
        if len(query_text) > MAX_QUERY_LENGTH:
            raise HTTPException(status_code=400, detail=f"Query cannot exceed {MAX_QUERY_LENGTH} characters")

        try:
            start_time = time.time() 
            result = pipeline_instance.query(query_text)
            end_time = time.time()
            duration = end_time - start_time
            logger.info(f"Query done in  : {duration:.3f} seconds")
            return result
        except Exception as e:
            logger.error(f"Error querying: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Error querying: {str(e)}")


@router.post("/uploadfile")
async def upload_file(file: UploadFile = File(...), current_user: User = Depends(get_current_user)):
    """
    Upload a file into the configured DATADIR.
    """
    with pipeline_lock:
        if pipeline_instance is None:
            return {"error": "Pipeline not ready yet"}
        try:
            # Validate extension
            _, ext = os.path.splitext(file.filename)
            ext = ext.lower()
            if ext not in ALLOWED_EXTENSIONS:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid file type '{ext}'. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
                )

            # Read the file content into memory
            contents = await file.read()

            # Validate file size
            if len(contents) == 0:
                raise HTTPException(status_code=400, detail="Uploaded file is empty")

            if len(contents) > MAX_FILE_SIZE:
                raise HTTPException(status_code=400, detail=f"File size cannot exceed {MAX_FILE_SIZE // 1024} KB")

            # Save file
            
            save_path = os.path.join(settings.DATADIR, file.filename)
            start_time = time.time()
            logger.info(f"Starting to upload to: {save_path}")
            os.makedirs(settings.DATADIR, exist_ok=True)

            with open(save_path, "wb") as buffer:
                buffer.write(contents)

            pipeline_instance._index_one(save_path)
            end_time = time.time()   
            duration = end_time - start_time

            logger.info(f"Upload with indexation done in: {duration:.3f} seconds")
            return {"message": f"File '{file.filename}' uploaded successfully.", "path": save_path}
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error saving file: {str(e)}")