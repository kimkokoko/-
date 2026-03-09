from dataclasses import dataclass


@dataclass
class CrawlStats:
    fetched_count: int = 0
    created_count: int = 0
    updated_count: int = 0
    failed_count: int = 0


class BaseCrawler:
    source_org: str = "UNKNOWN"

    def run(self, full: bool = False, from_date: str | None = None) -> CrawlStats:
        raise NotImplementedError
