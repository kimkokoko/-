from .base import BaseCrawler, CrawlStats


class CasesCrawler(BaseCrawler):
    source_org = "COURT"

    def run(self, full: bool = False, from_date: str | None = None) -> CrawlStats:
        # MVP stub: integrate official source connector here.
        return CrawlStats(fetched_count=0, created_count=0, updated_count=0, failed_count=0)
