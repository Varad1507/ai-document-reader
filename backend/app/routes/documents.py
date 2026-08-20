import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Document
from app.schemas import QuestionRequest
from app.services.pdf_service import extract_text
from app.services.storage_service import upload_file
from app.services.ai_service import answer_question

router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"]
)

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    file_bytes = await file.read()

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    try:
        extracted_text = extract_text(file_bytes)

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Unable to read PDF: {str(exc)}"
        )

    filename = file.filename or "document.pdf"
    unique_name = f"{uuid.uuid4()}_{filename}"

    try:
        upload_file(
            file_bytes=file_bytes,
            file_path=unique_name,
            content_type="application/pdf"
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to upload document: {str(exc)}"
        )

    document = Document(
        filename=filename,
        storage_path=unique_name,
        extracted_text=extracted_text,
        status="processed"
    )

    try:
        db.add(document)
        db.commit()
        db.refresh(document)

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Failed to save document metadata: {str(exc)}"
        )

    return {
        "message": "Document uploaded successfully.",
        "document_id": document.id,
        "filename": document.filename,
        "status": document.status,
        "text_length": len(extracted_text)
    }

@router.post("/{document_id}/ask")
async def ask_document(
    document_id: int,
    request: QuestionRequest,
    db: Session = Depends(get_db)
):

    document = (
        db.query(Document)
        .filter(Document.id == document_id)
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    if not document.extracted_text:
        raise HTTPException(
            status_code=400,
            detail="Document does not contain extracted text."
        )

    # Validate question
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    # Send document + question to Gemini
    try:
        answer = answer_question(
            document_text=document.extracted_text,
            question=question
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"AI processing failed: {str(exc)}"
        )

    return {
        "document_id": document.id,
        "question": question,
        "answer": answer
    }