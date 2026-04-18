from uuid import uuid4
from pathlib import Path
from sqlalchemy.orm import Session
from app.models import KnowledgeDocument
from app.services.file_service import extract_pdf_text
from app.services.chunk_service import chunk_pages
from app.services.embedding_service import generate_embeddings
from app.services.qdrant_service import upsert_chunks, delete_points_by_document


def list_documents(db: Session):
    return db.query(KnowledgeDocument).order_by(KnowledgeDocument.id.desc()).all()


def get_document(db: Session, document_id: int):
    return db.query(KnowledgeDocument).filter(KnowledgeDocument.id == document_id).first()


def check_duplicate_document(db: Session, title: str, original_name: str):
    return (
        db.query(KnowledgeDocument)
        .filter(
            KnowledgeDocument.title == title,
            KnowledgeDocument.original_name == original_name,
        )
        .first()
    )


def index_document(db: Session, document: KnowledgeDocument):
    pages = extract_pdf_text(document.file_path)
    joined_text = "\n\n".join([page["text"] for page in pages])

    document.extracted_text = joined_text
    document.status = "processing"
    db.commit()

    chunks = chunk_pages(pages)

    if not chunks:
        document.status = "empty"
        db.commit()
        db.refresh(document)
        return document

    embeddings = generate_embeddings([chunk["content"] for chunk in chunks])

    points = []
    for chunk, vector in zip(chunks, embeddings):
        points.append({
            "id": str(uuid4()),
            "vector": vector,
            "payload": {
                "document_id": document.id,
                "title": document.title,
                "original_name": document.original_name,
                "department": document.department,
                "branch": document.branch,
                "document_type": document.document_type,
                "page": chunk["page"],
                "chunk_index": chunk["chunk_index"],
                "content": chunk["content"],
            }
        })

    upsert_chunks(points, vector_size=len(embeddings[0]))

    document.status = "indexed"
    db.commit()
    db.refresh(document)

    return document


def reindex_document(db: Session, document: KnowledgeDocument):
    delete_points_by_document(document.id)
    return index_document(db, document)


def delete_document(db: Session, document: KnowledgeDocument):
    delete_points_by_document(document.id)

    file_path = Path(document.file_path)
    if file_path.exists():
        file_path.unlink()

    db.delete(document)
    db.commit()