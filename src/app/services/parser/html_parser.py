import re


def parse_html_to_text(html: str) -> str:
    # MVP lightweight parser: strip tags. Replace with BeautifulSoup/lxml if needed.
    text = re.sub(r"<[^>]+>", " ", html)
    return " ".join(text.split())
