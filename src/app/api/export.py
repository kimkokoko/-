from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.common import ExportRequest, ExportResponse
from app.services.exporter.gpts_exporter import export_for_gpts

router = APIRouter(prefix="/export", tags=["export"])


@router.post("/gpts", response_model=ExportResponse)
def create_gpts_export(req: ExportRequest, db: Session = Depends(get_db)):
    result = export_for_gpts(db, source_orgs=req.source_orgs, fmt=req.format)
    return ExportResponse(**result)
