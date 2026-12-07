# C2C Recruiter Outreach Pipeline

A command line tool I built to automate the repetitive parts of bench sales
outreach: finding fresh C2C hiring posts on LinkedIn, pulling recruiter
contact details out of them, and sending a first-touch email from a template.

## What it does

1. Logs in to LinkedIn (Selenium) and searches recent posts for C2C
   keywords: Java Developer C2C, Bench, Sales, W2, Full-Time, Hotlist.
2. Filters the results down to posts from the last 24 hours that look
   US-based, and drops obvious spam (training ads, placement-guarantee posts).
3. Extracts recruiter names and email addresses from the post text and
   dedupes them.
4. Writes the contact list to a CSV and sends a templated email to each
   recruiter through Gmail SMTP.

## Safety first: dry run and mock mode

Real sending is off by default. A normal run prints every email it would
send and saves them to `output/dry_run_log.json` so I can review before
anything goes out.

There is also a full mock mode that runs the whole pipeline against sample
posts in `data/sample_posts.json`. No LinkedIn login, no browser, no real
email. That is what the demo video uses:

```
python main.py --mock --dry-run
```

## Setup

```
pip install -r requirements.txt
cp .env.example .env   # fill in credentials for live runs
```

## Usage

```
python main.py --mock --dry-run              # demo on sample data
python main.py --dry-run                     # live search, no email sent
python main.py --send                        # live search and real sending
python main.py --mock --keywords "Java Developer C2C" W2
python main.py --since-hours 12
```

`--send` refuses to run together with `--mock`, since the sample data uses
fake addresses.

## Project layout

```
main.py                  entry point
c2c/auth.py              LinkedIn login (live or mock)
c2c/search.py            post search + sample data loader
c2c/filters.py           recency, US-only, spam filters
c2c/extract.py           recruiter email/name extraction
c2c/mailer.py            template rendering, dry run, SMTP sending
c2c/config.py            env-based configuration
templates/               email template
data/sample_posts.json   sample posts for mock mode
tests/                   unit tests for filters and extraction
```

## Tests

```
python -m unittest discover tests
```

## Notes

I used an AI assistant to help draft parts of this code while building it.
