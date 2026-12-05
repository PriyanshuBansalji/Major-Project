import os
import uuid
from typing import List
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.knowledge import KnowledgeDocument
from app.schemas.knowledge import DocumentResponse, SearchQueryRequest, SearchResponse
from app.services.rag.engine import RAGEngine

router = APIRouter()


@router.get("/knowledge/documents", response_model=List[DocumentResponse])
def list_documents(db: Session = Depends(get_db)):
    return db.query(KnowledgeDocument).order_by(KnowledgeDocument.created_at.desc()).all()


@router.post("/knowledge/documents", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    title: str = Form(...),
    db: Session = Depends(get_db)
):
    ext = file.filename.split(".")[-1].lower() if "." in file.filename else ""
    if ext not in ["txt", "md", "pdf"]:
        raise HTTPException(status_code=400, detail="Only .txt, .md, and .pdf documents are supported")

    content_bytes = await file.read()
    if len(content_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Document exceeds 10MB limit")

    text_content = ""
    if ext in ["txt", "md"]:
        text_content = content_bytes.decode("utf-8", errors="replace")
    elif ext == "pdf":
        try:
            import io
            import pypdf
            reader = pypdf.PdfReader(io.BytesIO(content_bytes))
            pages_text = []
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    pages_text.append(page_text)
            text_content = "\n".join(pages_text)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"PDF extraction failed: {str(e)}")

    if not text_content.strip():
        raise HTTPException(status_code=400, detail="Document does not contain readable text")

    doc_id = f"doc-{uuid.uuid4().hex[:10]}"
    rag = RAGEngine.get_instance()
    chunk_count = rag.add_document(
        doc_id=doc_id,
        title=title,
        content=text_content,
        metadata={"filename": file.filename, "file_type": ext}
    )

    db_doc = KnowledgeDocument(
        doc_id=doc_id,
        title=title,
        filename=file.filename,
        file_type=ext,
        file_size=len(content_bytes),
        chunk_count=chunk_count,
        status="indexed"
    )
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)
    return db_doc


@router.delete("/knowledge/documents/{doc_id}")
def delete_document(doc_id: str, db: Session = Depends(get_db)):
    db_doc = db.query(KnowledgeDocument).filter(KnowledgeDocument.doc_id == doc_id).first()
    if not db_doc:
        raise HTTPException(status_code=404, detail="Document not found")

    rag = RAGEngine.get_instance()
    rag.delete_document(doc_id)

    db.delete(db_doc)
    db.commit()
    return {"status": "success", "message": f"Document {doc_id} deleted"}


@router.post("/knowledge/search", response_model=SearchResponse)
def search_knowledge(payload: SearchQueryRequest):
    rag = RAGEngine.get_instance()
    results = rag.search(payload.query, top_k=payload.top_k)
    return SearchResponse(
        query=payload.query,
        results=results,
        total_found=len(results)
    )

