"""Email composition and sending.

Dry run is the default: it prints the exact emails that would go out and
writes them to output/dry_run_log.json. Real sending only happens with
--send, and even then only after the dry run has been reviewed.
"""
import json
import os
import smtplib
from email.message import EmailMessage

from .config import Config

DEFAULT_TEMPLATE = """Subject: Bench sales - Java developers available for C2C

Hi {recruiter_name},

I saw your post about the {keyword} requirement. We have pre-vetted Java
developers on our bench who can join immediately on a C2C basis.

Quick summary:
- 5+ years of production Java / Spring Boot experience
- Available for US time zones
- Can share resumes and rate expectations today

Would you like me to send over the hotlist?

Thanks,
{sender_name}
"""


def load_template(path="templates/email_template.txt"):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return f.read()
    return DEFAULT_TEMPLATE


def compose(recruiter, template, config: Config):
    body = template.format(
        recruiter_name=recruiter.name,
        keyword=recruiter.keyword_matched or "C2C",
        sender_name=config.sender_name or "Bench Sales Team",
    )
    subject, _, rest = body.partition("\n")
    return subject.replace("Subject:", "").strip(), rest.strip()


def send_all(recruiters, config: Config, dry_run=True, template_path="templates/email_template.txt"):
    template = load_template(template_path)
    planned = []
    for r in recruiters:
        subject, body = compose(r, template, config)
        planned.append({"to": r.email, "subject": subject, "body": body})

    if dry_run:
        print(f"[mailer] DRY RUN: {len(planned)} emails would be sent\n")
        for p in planned:
            print("=" * 60)
            print(f"To: {p['to']}")
            print(f"Subject: {p['subject']}")
            print("-" * 60)
            print(p["body"])
            print()
        os.makedirs("output", exist_ok=True)
        with open("output/dry_run_log.json", "w", encoding="utf-8") as f:
            json.dump(planned, f, indent=2)
        print(f"[mailer] dry run log written to output/dry_run_log.json")
        return planned

    config.require_gmail()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(config.gmail_address, config.gmail_app_password)
        for p in planned:
            msg = EmailMessage()
            msg["From"] = config.gmail_address
            msg["To"] = p["to"]
            msg["Subject"] = p["subject"]
            msg.set_content(p["body"])
            smtp.send_message(msg)
            print(f"[mailer] sent to {p['to']}")
    return planned
