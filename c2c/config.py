"""Configuration loading for the pipeline.

Everything sensitive comes from environment variables (see .env.example).
Nothing here ever gets committed with real values.
"""
import os
from dataclasses import dataclass, field

DEFAULT_KEYWORDS = [
    "Java Developer C2C",
    "Bench",
    "Sales",
    "W2",
    "Full-Time",
    "Hotlist",
]

# Words that mark a post as spam or irrelevant for C2C staffing.
SPAM_MARKERS = [
    "training and placement",
    "100% placement guarantee",
    "enroll now",
    "course",
    "webinar",
]


@dataclass
class Config:
    linkedin_email: str = field(default_factory=lambda: os.getenv("LINKEDIN_EMAIL", ""))
    linkedin_password: str = field(default_factory=lambda: os.getenv("LINKEDIN_PASSWORD", ""))
    gmail_address: str = field(default_factory=lambda: os.getenv("GMAIL_ADDRESS", ""))
    gmail_app_password: str = field(default_factory=lambda: os.getenv("GMAIL_APP_PASSWORD", ""))
    sender_name: str = field(default_factory=lambda: os.getenv("SENDER_NAME", ""))
    keywords: list = field(default_factory=lambda: list(DEFAULT_KEYWORDS))
    since_hours: int = 24
    us_only: bool = True

    def require_linkedin(self):
        missing = [k for k, v in {
            "LINKEDIN_EMAIL": self.linkedin_email,
            "LINKEDIN_PASSWORD": self.linkedin_password,
        }.items() if not v]
        if missing:
            raise RuntimeError(
                "Live mode needs credentials in .env: " + ", ".join(missing)
            )

    def require_gmail(self):
        missing = [k for k, v in {
            "GMAIL_ADDRESS": self.gmail_address,
            "GMAIL_APP_PASSWORD": self.gmail_app_password,
        }.items() if not v]
        if missing:
            raise RuntimeError(
                "Sending needs credentials in .env: " + ", ".join(missing)
            )
