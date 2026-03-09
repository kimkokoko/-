from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Chunk, Document, DocumentVersion
from app.schemas.common import ChunkOut, DocumentOut

router = APIRouter(prefix="/documents", tags=["documents"])


@router.get("", response_model=list[DocumentOut])
def list_documents(source_org: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Document)
    if source_org:
        query = query.filter(Document.source_org == source_org)
    return query.order_by(Document.id.desc()).limit(200).all()


@router.get("/{document_id}", response_model=DocumentOut)
def get_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="document not found")
    return doc


@router.get("/{document_id}/chunks", response_model=list[ChunkOut])
def get_document_chunks(document_id: int, db: Session = Depends(get_db)):
    version = (
        db.query(DocumentVersion)
        .filter(DocumentVersion.document_id == document_id, DocumentVersion.is_latest.is_(True))
        .first()
    )
    if not version:
        return []
    return db.query(Chunk).filter(Chunk.document_version_id == version.id).order_by(Chunk.chunk_no.asc()).all()
