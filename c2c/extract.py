"""Pull recruiter contact details out of post text."""
import re

from .models import Post, Recruiter

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

# Common personal domains that are usually not recruiter work addresses.
FREE_MAIL = {"gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "aol.com"}

KEYWORD_PATTERNS = [
    ("Java Developer C2C", re.compile(r"java developer", re.I)),
    ("Bench", re.compile(r"\bbench\b", re.I)),
    ("Sales", re.compile(r"\bsales\b", re.I)),
    ("W2", re.compile(r"\bw2\b", re.I)),
    ("Full-Time", re.compile(r"full[\s-]?time", re.I)),
    ("Hotlist", re.compile(r"hot\s?list", re.I)),
]


def match_keyword(text: str) -> str:
    for label, pat in KEYWORD_PATTERNS:
        if pat.search(text):
            return label
    return ""


def extract_recruiters(posts):
    """One Recruiter per unique email found, deduped by address."""
    seen = {}
    for post in posts:
        emails = EMAIL_RE.findall(post.text)
        for email in emails:
            email = email.strip(".").lower()
            domain = email.split("@")[-1]
            if email in seen:
                continue
            seen[email] = Recruiter(
                name=_clean_author(post.author),
                email=email,
                source_post_url=post.url,
                keyword_matched=match_keyword(post.text),
                extra={"free_mail_domain": domain in FREE_MAIL},
            )
    recruiters = list(seen.values())
    print(f"[extract] {len(recruiters)} unique recruiter emails")
    return recruiters


def _clean_author(author: str) -> str:
    # Scraped names often carry title fragments like "John Doe, 1st".
    return re.split(r"[,\u00b7]", author)[0].strip() or "Recruiter"
