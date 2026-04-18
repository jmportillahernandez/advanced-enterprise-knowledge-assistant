# Advanced Enterprise Knowledge Assistant with Qdrant

Asistente avanzado de conocimiento empresarial basado en RAG y Qdrant, capaz de responder preguntas usando documentos PDF como fuente de contexto.

## Features
- PDF ingestion
- Text extraction
- Chunking
- Embeddings generation
- Vector storage with Qdrant
- Semantic search with metadata filters
- Document listing
- Reindexing
- Document deletion
- Contextual answers with sources

## Stack
- Python
- FastAPI
- MySQL
- OpenAI API
- Qdrant
- pypdf

## Requirements
- Python 3.11+
- MySQL
- Docker (optional, recommended for Qdrant)

## Run Qdrant
```bash
docker compose up -d


SQL

CREATE DATABASE enterprise_knowledge CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE enterprise_knowledge;

CREATE TABLE knowledge_documents (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    original_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    department VARCHAR(100) NULL,
    branch VARCHAR(100) NULL,
    document_type VARCHAR(100) NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'uploaded',
    extracted_text LONGTEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

Instalacion
pip install -r requirements.txt
cp .env.example .env

Correr
uvicorn app.main:app --reload

Endpoints
GET /knowledge/
POST /knowledge/upload
POST /knowledge/{document_id}/reindex
DELETE /knowledge/{document_id}
POST /assistant/ask

EJEMPLOS DE USO
Levantar FastAPI

uvicorn app.main:app --reload

Listar documentos

curl "http://127.0.0.1:8000/knowledge/"

Subir documento

curl -X POST "http://127.0.0.1:8000/knowledge/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "title=Documento de prueba" \
  -F "department=IT" \
  -F "branch=Main" \
  -F "document_type=Policy" \
  -F "file=@/path/to/document.pdf"

  Preguntar

  curl -X POST "http://127.0.0.1:8000/assistant/ask" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d "{\"question\":\"¿Cuál es la política de vacaciones?\",\"top_k\":5}"

Preguntar por documento específico

curl -X POST "http://127.0.0.1:8000/assistant/ask" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d "{\"question\":\"¿Cuál es la política de vacaciones?\",\"top_k\":5,\"document_id\":1}"


Reindexar

curl -X POST "http://127.0.0.1:8000/knowledge/1/reindex" \
  -H "accept: application/json"

Eliminar

curl -X DELETE "http://127.0.0.1:8000/knowledge/1" \
  -H "accept: application/json"
