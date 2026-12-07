"""Filtering: keep recent, US-based, non-spam posts."""
import re

from .config import SPAM_MARKERS, Config
from .models import Post

US_HINTS = [
    "us only", "usa", "united states", "u.s.", "us citizen", "gc",
    "green card", "w2", "corp to corp", "c2c",
]
US_CITIES = [
    "new york", "chicago", "dallas", "austin", "houston", "atlanta",
    "seattle", "boston", "san francisco", "los angeles", "new jersey",
    "virginia", "texas", "california", "florida", "georgia", "ohio",
    "remote - us", "remote (us)", "remote, us",
]


def is_recent(post: Post, config: Config) -> bool:
    return post.age_hours() <= config.since_hours


def looks_us_based(post: Post) -> bool:
    hay = (post.text + " " + post.location).lower()
    return any(h in hay for h in US_HINTS + US_CITIES)


def is_spam(post: Post) -> bool:
    text = post.text.lower()
    if any(m in text for m in SPAM_MARKERS):
        return True
    # Posts that are mostly hashtags or emoji with no contact info.
    if len(re.findall(r"#\w+", post.text)) > 12:
        return True
    return False


def apply_filters(posts, config: Config):
    kept, dropped = [], {"old": 0, "non_us": 0, "spam": 0}
    for p in posts:
        if not is_recent(p, config):
            dropped["old"] += 1
        elif config.us_only and not looks_us_based(p):
            dropped["non_us"] += 1
        elif is_spam(p):
            dropped["spam"] += 1
        else:
            kept.append(p)
    print(f"[filter] kept {len(kept)}, dropped {dropped}")
    return kept
