"""Data shapes shared across the pipeline."""
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone


@dataclass
class Post:
    """One LinkedIn post as scraped (or loaded from sample data)."""
    author: str
    text: str
    posted_at: datetime
    url: str = ""
    location: str = ""

    def age_hours(self, now=None):
        now = now or datetime.now(timezone.utc)
        if self.posted_at.tzinfo is None:
            self.posted_at = self.posted_at.replace(tzinfo=timezone.utc)
        return (now - self.posted_at).total_seconds() / 3600

    def to_dict(self):
        d = asdict(self)
        d["posted_at"] = self.posted_at.isoformat()
        return d


@dataclass
class Recruiter:
    """A recruiter contact extracted from a post."""
    name: str
    email: str
    source_post_url: str = ""
    keyword_matched: str = ""
    extra: dict = field(default_factory=dict)

    def to_dict(self):
        return asdict(self)
