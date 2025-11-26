#  Documentation RAG Pipeline

---

## I. ARCHITECTURE & SCRIPTS

### 1. Chargement des documents
- Prend en charge les formats **`.pdf`**, **`.txt`**, **`.md`** depuis `DATADIR` (défini dans `core.config`).
- Utilise :
  - **PyPDFLoader** pour les PDF → découpés en pages.
  - **TextLoader** pour les fichiers texte/markdown.
- Chaque document est encapsulé dans un objet **Document** avec métadonnées (ex. : `"source": "chemin/vers/fichier"`).

---

### 2. Découpage en morceaux / Prétraitement
- **RecursiveCharacterTextSplitter** divise les documents longs en chunks :
  - `chunk_size = 500`
  - `chunk_overlap = 64`
- Préserve les limites (paragraphes, phrases, espaces).
- Garantit des entrées adaptées pour l’embedding et la recherche.

---

### 3. Récupérateurs
Deux stratégies de récupération sont combinées :

- 🔹 **BM25Retriever (lexical)**  
  Basé sur la fréquence des mots-clés → idéal pour les correspondances exactes.

- 🔹 **LanceDB Retriever (dense)**  
  - Stocke les embeddings (par défaut : `BAAI/bge-base-en-v1.5`).  
  - Permet la recherche par **similarité sémantique**.

---

### 4. Ensemble Retriever (Hybrid)
- Combine **BM25 (lexical)** et **LanceDB (vectoriel)**.  
- Pondération : `weights = [0.5, 0.5]`.  
- Avantage : équilibre entre correspondances exactes et contexte sémantique.

---

### 5. Reranking
- Après récupération, les documents sont reclassés via un **CrossEncoder** (`utils.helpers.rerank`).  
- Le modèle réévalue chaque paire *requête-document*.  
- Objectif : promouvoir les segments les plus pertinents.

---

### 6. Requête LLM
- Utilise **Flan-T5-base** (HuggingFace pipeline).  
- Prompt standardisé :  


- Garantit des réponses fondées, sans hallucinations.

---

### 7. Sortie
Format de sortie :
{
"answer": "...",
"sources": [
  {
    "source": "path/to/doc",
    "content": ["chunk1", "chunk2"]
  }
]
}



---

### 8 Archtiecture
```
├── api/
│   ├── __init__.py
│   ├── main.py          # FastAPI app
│   ├── models.py        # Pydantic models
│   └── endpoints.py     # Route handlers
├── core/
│   ├── __init__.py
│   ├── rag_pipeline.py  # Pipeline RAG
│   └── config.py        # Configuration
├── utils/
│   ├── __init__.py
│   └── helpers.py
├── data/                # Stockage des documents
├── docker-compose.yml
├── DockerFile
├── eval_tests.py
```
--
### 9 Architecture RAG
```
┌──────────────────┐
│  User Query (Q)  │
└─────────┬────────┘
          │
┌─────────▼─────────┐
│ Ensemble Retriever│
│ - BM25 (lexical)  │
│ - LanceDB (dense) │
└─────────┬─────────┘
          │
┌─────────▼─────────┐
│   Candidates Docs │
└─────────┬─────────┘
          │
┌─────────▼─────────┐
│    Reranker       │
│ (CrossEncoder)    │
└─────────┬─────────┘
          │
┌─────────▼─────────┐
│ Context Builder   │
└─────────┬─────────┘
          │
┌─────────▼─────────┐
│   LLM (Flan-T5)   │
│ Answer w/context  │
└─────────┬─────────┘
          │
┌─────────▼─────────┐
│ Answer + Sources  │
└───────────────────┘
```
--
## II. INSTALLATION

- Cloner le repository du RAG.
faire tourner l'application avec docker-compose up --build

- Le directory pour faire persister la base de données est déja spécifié dans le docker-compose
**./lancedb:/tmp/lancedb**
lancedb sera crée automatiquement au lancement du docker-compose

- Les environnements de variables sont spécifiés dans le docker-compose 

- L’API tourne sur le port 8006.

- Par défaut un user admin sera crée pour pouvoir accéder à l'api
 avec une base de donnés SQLite simple
 
- Deux endpoints disponibles :

**/query** → poser une question

curl -X POST http://127.0.0.1:8006/rag/query  \
 -u admin:secret123   \
 -H "Content-Type: application/json"\
 -d '{"query":"what is eiffel tower?"}


**/uploadfile** → uploader des documents

curl -X POST "http://localhost:8006/rag/uploadfile" \
 -u admin:secret123   \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/var/www/html/disk2/rag/livrable.pdf"

## III. TESTS

- Tests automatisés via script :

python eval_tests.py --tests tests.json --out results.json --alpha 0.3

avec **alpha**
Final = α * K + (1 - α) * S
K = Keyword relevance (0–1)
S = Source relevance (0–1)
α = poids entre lexical et sémantique



## IV Analyse résultats
### 1- Analyse pertinence des sources détectées
- On a fait deux types de tests:
- 1. test basé seulement sur la semantique (en utilsant un query qui a le même sens )
Si on fait un query sur un document à propos de la "création d'une fonction lamba", on a reformuler le query pour que ça ait le même sens
Par exemple on a le query "how to build lambda functions with java ? "
Il a capturé le résultat venant d'autre fichiers à part java, par exemple "/data/documents/data/19\_building-lambda-functions-with-rust.md" ce qui est normal vu qu'non a la recherche sémantique et la strucutre des documents dans /data/documents/data/19\_building-lambda-functions-with-rust.md et /data/documents/data/19\_building-lambda-functions-with-java.md sont à peu près les mêmes

| ID                | Query                                      | Source                                                                | Lexical Score | Semantic Score | Combined Score | Expected Source Match | Matched Keywords | Content Preview                                                                |
| ----------------- | ------------------------------------------ | --------------------------------------------------------------------- | ------------- | -------------- | -------------- | --------------------- | ---------------- | ------------------------------------------------------------------------------ |
| rag_internal_08   | how to build lambda functions with java ?  | /data/documents/data/19_building-lambda-functions-with-rust.md        | 0.0833        | 0.5085         | 0.3809         | false                 | lambda           | cargo lambda new my-function … cargo lambda build --release … AWS Grav...      |
| rag_internal_08   | how to build lambda functions with java ?  | /data/documents/data/15_building-lambda-functions-with-java.md        | 0.1           | 0.8891         | 0.6523         | false                 | java, lambda     | AWS Lambda Developer Guide … OrderHandler.java (contains main handler)…        |
| rag_internal_08   | how to create lambda functions with java ? | /data/documents/data/18_building-lambda-functions-with-powershell.md  | 0.1154        | 0.13           | 0.1256         | false                 | create, lambda   | instructions on how to do this … AWSLambdaPSCore module … create...            |
| rag_internal_08   | how to create lambda functions with java ? | /data/documents/data/10_understanding-lambda-function-scaling.md      | 0.1111        | 0.0787         | 0.0884         | false                 | create, lambda   | … Lambda limits how fast your functions can scale … concurrency scaling rate … |




Après si on change le query en "how to build lambda functions with a programming language ? " pour essayer de capturer tous les documents comme /data/documents/data/19\_building-lambda-functions-with-rust.md ou /data/documents/data/19\_building-lambda-functions-with-java.md il ne capture pas ces documents mais plutot un document qui parle de tous les langugaes de programmatioon utilisés pour lambda, ce qui peut s'explquer encore par le terme programming langage dans le RAG et le RAG a intépreté cela comme l'ensemble des langages, comme dans le content du document qui est "TypeScript, JavaScript, Python, Java, C#/.Net, or Go… define design with code"

| ID                | Query                                                        | Source                                                                   | Lexical Score | Semantic Score | Combined Score | Expected Source Match | Matched Keywords | Content Preview                                                              |
| ----------------- | ------------------------------------------------------------ | ------------------------------------------------------------------------ | ------------- | -------------- | -------------- | --------------------- | ---------------- | ---------------------------------------------------------------------------- |
| rag_internal_08   | how to create lambda functions with a programming language ? | /data/documents/data/07_lambda-runtimes.md                              | 0.1129        | 0.4384         | 0.3407         | false                 | java, lambda     | Python and Node.js offer the fastest performance… Java slower to initialize… |
| rag_internal_08   | how to create lambda functions with a programming language ? | /data/documents/data/06_using-lambda-with-infrastructure-as-code-iac.md | 0.1373        | 0.9756         | 0.7241         | false                 | java, lambda     | TypeScript, JavaScript, Python, Java, C#/.Net, or Go… define design with code… |
 --
- 2. test basé seulement sur l'exact-matching
Le test se focalise sur les  mots exactes, cette fois ci, on a testé avec des query qui n'ont  pas les mots exactes dans un fichier 
par exemple "build function in sql"
Aucun résultat n' a été obtenu, vu que les documents ne parlent pas du tout de sql et de plus dans le query si on parle de sens uniquement et qu'on dit "build function in sql" le sens est encore vague et ne reflète pas "build a lambda function"

| ID              | Query                       | Source                                                                | Lexical Score | Semantic Score | Combined Score | Expected Source Match | Matched Keywords | Content Preview                                                                       |
| --------------- | --------------------------- | --------------------------------------------------------------------- | ------------- | -------------- | -------------- | --------------------- | ---------------- | ------------------------------------------------------------------------------------- |
| rag_internal_08 | how to build function in sql ? | /data/documents/data/12_building-lambda-functions-with-typescript.md | 0.0833        | 0.0019         | 0.0264         | false                 | —                | in S3 bucket ${bucketName}`); return 'Success'; … error.message : 'Unknown error' } … |
| rag_internal_08 | how to build function in sql ? | Unknown                                                               | 0.0           | 0.0007         | 0.0005         | false                 | lambda           | # Building Lambda functions with Python                                               |
| rag_internal_08 | how to build function in sql ? | /data/documents/data/17_building-lambda-functions-with-c.md           | 0.1           | 0.0006         | 0.0304         | false                 | lambda           | manages the interaction between Lambda and your function code … Amazon.Lambda…        |



Mais si on utilise "how to build lambda function with sql" on a récupéré quelques docuemnts  
| ID              | Query                              | Source                                                             | Lexical Score | Semantic Score | Combined Score | Expected Source Match | Matched Keywords | Content Preview                                                                |
| --------------- | ---------------------------------- | ------------------------------------------------------------------ | ------------- | -------------- | -------------- | --------------------- | ---------------- | ------------------------------------------------------------------------------ |
| rag_internal_08 | how to build lambda function in sql ? | /data/documents/data/19_building-lambda-functions-with-rust.md    | 0.1064        | 0.1749         | 0.1544         | false                 | lambda           | cargo lambda new my-function … cargo lambda build --release … AWS Grav…        |
| rag_internal_08 | how to build lambda function in sql ? | /data/documents/data/19_building-lambda-functions-with-python.md  | 0.0909        | 0.0802         | 0.0834         | false                 | lambda           | # Building Lambda functions with Python                                        |
| rag_internal_08 | how to build lambda function in sql ? | /data/documents/data/19_building-lambda-functions-with-rust.md    | 0.1026        | 0.6529         | 0.4878         | false                 | lambda           | AWS Lambda Developer Guide … Handler: rust.handler … Runtime: provided.al2023… |

Dans ce cas le score sémantique est plus élevé même s'il n'y a pas d'exact-matching des mots car le RAG a pu capturer le sens du "building lambda".

En résumé, la recherche hybride du RAG le permet de capturer au mieux le sens du query qu'on lui donne.
La recherche lexicale permet d'obtenir des documents exactes mais en même temps avec la recherche sémantique, ça lui permet de retrouver des documents qui ont le même sens ou contexte venant du query.


### 2-  Etudes des limites RAG
- 1. Une des premières limites constatée du RAG c'est la puissance du modèle utilisé à générer la réponse suivant les query donnés au RAG.
  Par exemple, si on demande **what is Apache Kafka?**
  La source correspondante est:
        "AWS Lambda\nDeveloper Guide\nUsing Lambda with Apache Kafka\nLambda supports Apache Kafka as an event source. Apache Kafka is an open-source event \nstreaming platform designed to handle high-throughput, real-time data pipelines and streaming \napplications. There are two main ways to use Lambda with Apache Kafka:\n• the section called “MSK” – Amazon Managed Streaming for Apache Kafka (Amazon MSK) is \na fully-managed service by AWS. Amazon MSK helps automate management of your Kafka",
        "ﬁltering”.\nThis section focuses on event ﬁltering for self-managed Apache Kafka event sources.\nNote\nSelf-managed Apache Kafka event source mappings only support ﬁltering on the value\nkey.\nTopics\n• Self-managed Apache Kafka event ﬁltering basics\nSelf-managed Apache Kafka event ﬁltering basics\nSuppose a producer is writing messages to a topic in your self-managed Apache Kafka cluster, \neither in valid JSON format or as plain strings. An example record would look like the following,",
        "By default, Lambda is not permitted to perform the required or optional actions for a self-\nmanaged Apache Kafka cluster. You must create and deﬁne these actions in an IAM trust policy\nSelf-managed Apache Kafka\n1186"
  La réponse est **an open-source event streaming platform designed to handle high-throughput, real-time data pipelines and streaming applications.**

  Mais si on demande **explain me Apache Kafka**
 Avec la même source, le modèle donnera comme réponse **Apache Kafka is Self-managed Apache Kafka 1208**
or ces deux questions devraient avoir à peu près la même réponse.

- 2. La deuxième limite c'est au niveau du chunking,  nous sommes limités à une taille fixe du chunking qui est de 500 car le nombre limite de tokens pour notre modèle est 512. Or la taille du chunking affecte la vitesse d'indexation du modèle.


- 3. Un des problèmes avec le modèle du RAG est la constance de la réponse du modèle. Si on pose la même question au modèle plusieurs fois, la réponse n'est pas la même.