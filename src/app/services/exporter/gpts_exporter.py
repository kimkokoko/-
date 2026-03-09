from datetime import datetime
from pathlib import Path

from sqlalchemy.orm import Session

from app.config import settings
from app.models import Document, DocumentVersion


def export_for_gpts(db: Session, source_orgs: list[str], fmt: str = "md") -> dict:
    export_id = f"exp_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
    out_dir = Path(settings.data_root) / "exports" / export_id
    out_dir.mkdir(parents=True, exist_ok=True)

    docs = db.query(Document).filter(Document.source_org.in_(source_orgs)).all()
    file_count = 0
    for doc in docs:
        latest_ver = (
            db.query(DocumentVersion)
            .filter(DocumentVersion.document_id == doc.id, DocumentVersion.is_latest.is_(True))
            .first()
        )
        if not latest_ver or not latest_ver.parsed_text_path:
            continue

        content = Path(latest_ver.parsed_text_path).read_text(encoding="utf-8")
        fname = f"{doc.source_org}_{doc.source_type}_{(doc.publication_date or doc.decision_date or datetime.utcnow().date())}_{doc.source_doc_id}_v{latest_ver.version_no}.{fmt}"
        (out_dir / fname).write_text(content, encoding="utf-8")
        file_count += 1

    return {"export_id": export_id, "files": file_count, "path": str(out_dir)}
