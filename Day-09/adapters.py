"""Day 09 optional adapters. All outbound actions are opt-in and use synthetic demo data.

Persistence model: local CSV remains the authoritative Day08 training record;
Google Sheets and Gmail are best-effort *optional mirrors*, not transactions.
"""
from __future__ import annotations
import csv
import logging
import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
from threading import Lock
from tools import HEADERS, request_id, validate_handoff, save_approved_demo_draft

log = logging.getLogger("loomora.adapters")
_guard = Lock()  # single-process only; not multi-worker transaction guarantee

def enabled(name: str) -> bool:
    return os.getenv(name, "0").strip() == "1"

def demo_record_row(draft: dict) -> list:
    """Mirror the exact locally validated fields; no real invoice or transaction."""
    v = validate_handoff(draft)
    return [request_id(draft), v.customer_name, v.item, v.qty,
            v.requested_date, str(v.urgent), v.notes,
            draft['demo_total_inr'], "owner_approved_demo_draft"]

def append_to_sheet_if_enabled(draft: dict) -> str:
    if not enabled("ENABLE_GOOGLE_SHEETS"):
        return "SHEETS_DISABLED"
    sheet_id = os.getenv("SHEET_ID", "").strip()
    path = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "credentials.json")
    if not sheet_id or not Path(path).is_file():
        return "SHEETS_NOT_CONFIGURED"
    try:
        import gspread  # optional external dependency
        client = gspread.service_account(filename=path)
        ws = client.open_by_key(sheet_id).sheet1
        rid = request_id(draft)
        # Best-effort remote duplicate check; not atomic across processes.
        existing = ws.col_values(1)
        if rid in existing:
            return "SHEETS_ALREADY_PRESENT"
        if not existing:
            ws.append_row(HEADERS, value_input_option="RAW")
        ws.append_row(demo_record_row(draft), value_input_option="RAW")
        log.info("Optional Google Sheet wrote one fictional demo row; id=%s",rid)
        return "SHEETS_WRITTEN"
    except Exception:
        log.exception("Optional Sheets mirror failed; local fictional draft still retained")
        return "SHEETS_FAILED_CHECK_MANUALLY"

def email_owner_if_enabled(draft: dict) -> str:
    if not enabled("ENABLE_GMAIL"):
        return "GMAIL_DISABLED"
    sender = os.getenv("GMAIL_ADDRESS", "").strip()
    recipient = os.getenv("OWNER_EMAIL", "").strip()
    password = os.getenv("GMAIL_APP_PASSWORD", "").replace(" ", "").strip()
    if not sender or not recipient or not password:
        return "GMAIL_NOT_CONFIGURED"
    try:
        record = validate_handoff(draft)
        msg = EmailMessage()
        msg["From"] = sender
        msg["To"] = recipient
        msg["Subject"] = f"Loomora DEMO owner-reviewed draft {request_id(draft)}"
        msg.set_content(
            "TRAINING ONLY — no real order, booking, payment, inventory or shipping.\n"
            f"Customer demo name: {record.customer_name}\n"
            f"Product: {record.qty} x {record.item}\n"
            f"Requested date (NOT confirmed): {record.requested_date}\n"
            f"Illustrative demo amount: INR {draft['demo_total_inr']}\n"
            f"Reference: {request_id(draft)}\n")
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as smtp:
            smtp.login(sender, password)
            smtp.send_message(msg)
        log.info("Optional owner-only demo email sent; id=%s",request_id(draft))
        return "GMAIL_SENT"
    except Exception:
        log.exception("Optional owner-only Gmail notification failed")
        return "GMAIL_FAILED_CHECK_MANUALLY"

def save_with_optional_adapters(draft: dict, *, path="data/approved_demo_drafts.csv") -> str:
    """Called only from the Day08 Operations node AFTER explicit owner approval.

    No external side effects on ALREADY_RECORDED. If an external write fails,
    fail closed on retries (not automatic replays); manual reconcile is needed.
    """
    with _guard:
        receipt = save_approved_demo_draft(draft, path=path)
        if receipt.startswith("ALREADY_RECORDED_DEMO:"):
            return receipt+" | EXTERNAL_SKIPPED_DUPLICATE"
        if not receipt.startswith("RECORDED_DEMO_DRAFT:"):
            raise RuntimeError("Unexpected local recording state")
        sheets = append_to_sheet_if_enabled(draft)
        gmail = email_owner_if_enabled(draft)
        # External statuses are returned to owner/test output; do not claim all succeeded.
        return receipt+" | "+sheets+" | "+gmail
