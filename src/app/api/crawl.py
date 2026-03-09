from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import CrawlJob
from app.schemas.common import CrawlJobOut, CrawlRunRequest
from app.services.crawler.cases_crawler import CasesCrawler
from app.services.crawler.moj_interp_crawler import MolegInterpCrawler
from app.services.crawler.pipc_crawler import PipcCrawler

router = APIRouter(prefix="/crawl", tags=["crawl"])

CRAWLER_MAP = {
    "COURT": CasesCrawler(),
    "MOLEG": MolegInterpCrawler(),
    "PIPC": PipcCrawler(),
}


@router.post("/run", response_model=CrawlJobOut)
def run_crawl(req: CrawlRunRequest, db: Session = Depends(get_db)):
    crawler = CRAWLER_MAP.get(req.source_org)
    if not crawler:
        raise HTTPException(status_code=400, detail="unsupported source_org")

    job = CrawlJob(source_org=req.source_org, status="running")
    db.add(job)
    db.commit()
    db.refresh(job)

    stats = crawler.run(full=req.full, from_date=req.from_date.isoformat() if req.from_date else None)
    job.status = "success"
    job.fetched_count = stats.fetched_count
    job.created_count = stats.created_count
    job.updated_count = stats.updated_count
    job.failed_count = stats.failed_count
    job.finished_at = datetime.utcnow()
    db.commit()
    db.refresh(job)
    return job


@router.get("/jobs/{job_id}", response_model=CrawlJobOut)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(CrawlJob).filter(CrawlJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="job not found")
    return job
