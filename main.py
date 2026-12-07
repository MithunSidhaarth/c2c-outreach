"""Command line entry point for the C2C outreach pipeline.

Typical demo run (no LinkedIn account, no real email):

    python main.py --mock --dry-run

Live run (needs .env credentials, sends real email):

    python main.py --send
"""
import argparse
import csv
import json
import os

from dotenv import load_dotenv

from c2c.auth import LinkedInSession
from c2c.config import Config
from c2c.extract import extract_recruiters
from c2c.filters import apply_filters
from c2c.mailer import send_all
from c2c.search import search_posts


def main():
    parser = argparse.ArgumentParser(description="C2C recruiter outreach pipeline")
    parser.add_argument("--mock", action="store_true",
                        help="use sample posts instead of a live LinkedIn session")
    parser.add_argument("--send", action="store_true",
                        help="actually send email (default is a dry run)")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the emails instead of sending (this is the default)")
    parser.add_argument("--since-hours", type=int, default=24,
                        help="only keep posts newer than this many hours")
    parser.add_argument("--keywords", nargs="*", default=None,
                        help="override the default C2C search keywords")
    parser.add_argument("--out", default="output/recruiters.csv",
                        help="where to write the extracted recruiter list")
    args = parser.parse_args()

    load_dotenv()
    config = Config(since_hours=args.since_hours)
    if args.keywords:
        config.keywords = args.keywords

    dry_run = not args.send
    if not dry_run and args.mock:
        parser.error("--send with --mock makes no sense; sample data has fake addresses")

    session = LinkedInSession(config, mock=args.mock)
    try:
        session.login()
        posts = search_posts(session, config)
    finally:
        session.close()

    posts = apply_filters(posts, config)
    recruiters = extract_recruiters(posts)

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "email", "keyword_matched", "source_post_url"])
        writer.writeheader()
        for r in recruiters:
            writer.writerow({k: r.to_dict()[k] for k in writer.fieldnames})
    print(f"[pipeline] wrote {len(recruiters)} recruiters to {args.out}")

    send_all(recruiters, config, dry_run=dry_run)

    if dry_run:
        print("\n[pipeline] dry run only. Review output/dry_run_log.json, "
              "then rerun with --send to deliver.")


if __name__ == "__main__":
    main()
