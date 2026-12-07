"""Smoke tests for the filtering and extraction stages."""
import unittest
from datetime import datetime, timedelta, timezone

from c2c.config import Config
from c2c.extract import extract_recruiters
from c2c.filters import apply_filters
from c2c.models import Post


def make_post(text, hours_old=2, location="Dallas, TX"):
    return Post(
        author="Test Author",
        text=text,
        posted_at=datetime.now(timezone.utc) - timedelta(hours=hours_old),
        location=location,
    )


class FilterTests(unittest.TestCase):
    def setUp(self):
        self.config = Config()

    def test_old_post_dropped(self):
        old = make_post("Java Developer C2C recruiter@example.com", hours_old=30)
        self.assertEqual(apply_filters([old], self.config), [])

    def test_non_us_dropped(self):
        post = make_post("Java developer needed in Bengaluru recruiter@example.in",
                         location="Bengaluru, India")
        self.assertEqual(apply_filters([post], self.config), [])

    def test_spam_dropped(self):
        spam = make_post("Enroll now in our course, 100% placement guarantee x@y.com")
        self.assertEqual(apply_filters([spam], self.config), [])

    def test_good_post_kept(self):
        good = make_post("Java Developer C2C role in Texas. recruiter@example.com")
        self.assertEqual(len(apply_filters([good], self.config)), 1)


class ExtractTests(unittest.TestCase):
    def test_email_extracted_and_deduped(self):
        posts = [
            make_post("Java Developer C2C. recruiter@example.com"),
            make_post("Bench candidates W2. recruiter@example.com"),
        ]
        recruiters = extract_recruiters(posts)
        self.assertEqual(len(recruiters), 1)
        self.assertEqual(recruiters[0].email, "recruiter@example.com")

    def test_keyword_matched(self):
        recruiters = extract_recruiters(
            [make_post("Looking for a Java Developer on C2C basis. a@b.com")]
        )
        self.assertEqual(recruiters[0].keyword_matched, "Java Developer C2C")


if __name__ == "__main__":
    unittest.main()
