from fastapi import APIRouter, Depends, File, Form, UploadFile, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import KnowledgeDocument
from app.schemas import (
    KnowledgeUploadResponse,
    KnowledgeListResponse,
    ActionResponse,
)
from app.services.knowledge_service import (
    list_documents,
    get_document,
    check_duplicate_document,
    index_document,
    reindex_document,
    delete_document,
)
from app.utils.storage import ensure_storage_dir, safe_filename, UPLOAD_DIR

router = APIRouter(prefix="/knowledge", tags=["Knowledge"])


@router.get("/", response_model=list[KnowledgeListResponse])
def list_knowledge_documents(db: Session = Depends(get_db)):
    return list_documents(db)


@router.post("/upload", response_model=KnowledgeUploadResponse)
async def upload_knowledge_document(
    title: str = Form(...),
    department: str = Form(None),
    branch: str = Form(None),
    document_type: str = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    duplicate = check_duplicate_document(db, title=title, original_name=file.filename)
    if duplicate:
        raise HTTPException(
            status_code=409,
            detail="A document with the same title and original filename already exists",
        )

    ensure_storage_dir()

    filename = safe_filename(file.filename)
    file_path = UPLOAD_DIR / filename
    content = await file.read()
    file_path.write_bytes(content)

    document = KnowledgeDocument(
        title=title,
        original_name=file.filename,
        file_path=str(file_path),
        department=department,
        branch=branch,
        document_type=document_type,
        status="uploaded",
        extracted_text=None,
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    document = index_document(db, document)
    return document


@router.post("/{document_id}/reindex", response_model=KnowledgeUploadResponse)
def reindex_knowledge_document(document_id: int, db: Session = Depends(get_db)):
    document = get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    document = reindex_document(db, document)
    return document


@router.delete("/{document_id}", response_model=ActionResponse)
def delete_knowledge_document(document_id: int, db: Session = Depends(get_db)):
    document = get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    delete_document(db, document)

    return {
        "message": f"Document {document_id} deleted successfully"
    }