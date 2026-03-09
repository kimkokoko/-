from .base import BaseCrawler, CrawlStats


class PipcCrawler(BaseCrawler):
    source_org = "PIPC"

    def run(self, full: bool = False, from_date: str | None = None) -> CrawlStats:
        return CrawlStats(fetched_count=0, created_count=0, updated_count=0, failed_count=0)
