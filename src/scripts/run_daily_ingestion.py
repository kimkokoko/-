from app.services.crawler.cases_crawler import CasesCrawler
from app.services.crawler.moj_interp_crawler import MolegInterpCrawler
from app.services.crawler.pipc_crawler import PipcCrawler


def main():
    for crawler in [CasesCrawler(), MolegInterpCrawler(), PipcCrawler()]:
        stats = crawler.run(full=False)
        print(crawler.source_org, stats)


if __name__ == "__main__":
    main()
