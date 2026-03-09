from datetime import date, datetime
from pydantic import BaseModel


class ChunkOut(BaseModel):
    id: int
    chunk_no: int
    section_title: str | None
    citation_label: str | None
    text: str

    class Config:
        from_attributes = True


class DocumentOut(BaseModel):
    id: int
    source_type: str
    source_org: str
    source_doc_id: str
    title: str
    publication_date: date | None
    decision_date: date | None
    case_number: str | None
    court_level: str | None
    url: str

    class Config:
        from_attributes = True


class CrawlRunRequest(BaseModel):
    source_org: str
    full: bool = False
    from_date: date | None = None


class CrawlJobOut(BaseModel):
    id: int
    source_org: str
    status: str
    fetched_count: int
    created_count: int
    updated_count: int
    failed_count: int
    started_at: datetime
    finished_at: datetime | None

    class Config:
        from_attributes = True


class ExportRequest(BaseModel):
    source_orgs: list[str]
    from_date: date | None = None
    to_date: date | None = None
    format: str = "md"


class ExportResponse(BaseModel):
    export_id: str
    files: int
    path: str
