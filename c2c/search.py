"""Find C2C hiring posts.

Live mode searches LinkedIn for each keyword and pulls the recent-posts HTML.
Mock mode reads sample posts from disk so the pipeline can be demoed end to
end without a LinkedIn account.
"""
import json
import re
from datetime import datetime, timezone
from html import unescape
from urllib.parse import quote_plus

from .config import Config
from .models import Post

SEARCH_URL = (
    "https://www.linkedin.com/search/results/content/"
    "?keywords={keywords}&datePosted=%22past-24h%22&sortBy=%22date_posted%22"
)


def search_posts(session, config: Config, mock_path="data/sample_posts.json"):
    """Return a list of Post objects matching the configured keywords."""
    if session.mock:
        return _load_sample_posts(mock_path)

    posts = []
    for kw in config.keywords:
        url = SEARCH_URL.format(keywords=quote_plus(kw))
        html = session.get(url)
        posts.extend(_parse_posts_html(html, kw))
    return posts


def _load_sample_posts(path):
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    posts = []
    for item in raw:
        posts.append(Post(
            author=item["author"],
            text=item["text"],
            posted_at=datetime.fromisoformat(item["posted_at"]),
            url=item.get("url", ""),
            location=item.get("location", ""),
        ))
    print(f"[search] loaded {len(posts)} sample posts")
    return posts


def _parse_posts_html(html, keyword):
    """Best-effort scrape of post text blocks out of the results page."""
    posts = []
    blocks = re.findall(
        r'<span class="break-words">(.*?)</span>', html, flags=re.S
    )
    for block in blocks:
        text = unescape(re.sub(r"<[^>]+>", " ", block)).strip()
        if len(text) < 40:
            continue
        posts.append(Post(
            author="unknown",
            text=text,
            posted_at=datetime.now(timezone.utc),
            url="",
        ))
    print(f"[search] {keyword!r}: {len(posts)} posts parsed")
    return posts
