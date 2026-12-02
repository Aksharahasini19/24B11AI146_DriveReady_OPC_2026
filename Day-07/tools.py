"""Loomora Day 07 — synthetic catalogue, Pydantic handoff, safe local demo logging.

No real product stock, booking, payment, customer or business is connected.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
CATALOGUE = {
    "cotton kurti": 799,
    "linen dupatta": 399,
    "silk scarf": 599,
    "basic blouse stitching": 499,
}
ITEM = Literal["cotton kurti", "linen dupatta", "silk scarf", "basic blouse stitching"]
HEADERS = ["request_id", "customer_name", "item", "qty", "requested_date",
           "urgent", "notes", "demo_total_inr", "status"]


def canonical_item(value: str) -> str:
    """Normalize the small, fictional Day 04 catalogue (not real inventory)."""
    name = " ".join(str(value).casefold().split())
    return {"cotton kurtis": "cotton kurti", "linen dupattas": "linen dupatta",
            "silk scarves": "silk scarf", "blouse stitching": "basic blouse stitching"}.get(name, name)


class DraftRequest(BaseModel):
    """Validated sales-to-operations hand-off; a draft, never an order booking."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    customer_name: str = Field(min_length=2, max_length=70)
    item: ITEM
    qty: int = Field(strict=True, ge=1, le=50)
    requested_date: str = Field(min_length=2, max_length=50)
    urgent: bool
    notes: str = Field(default="", max_length=250)

    @field_validator("item", mode="before")
    @classmethod
    def normalize_item(cls, value):
        return canonical_item(value) if isinstance(value, str) else value

    @field_validator("customer_name", "requested_date")
    @classmethod
    def must_not_be_blank(cls, value):
        if not value.strip():
            raise ValueError("Required detail cannot be empty")
        return value


def make_model_extractor():
    """Build a Gemini structured-output extractor only when running the live CLI."""
    from dotenv import load_dotenv
    from langchain_google_genai import ChatGoogleGenerativeAI

    load_dotenv(override=False)
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not key:
        raise RuntimeError("Missing GEMINI_API_KEY. Copy .env.example to .env and fill in the key locally.")
    model = os.getenv("GEMINI_MODEL", MODEL)
    llm = ChatGoogleGenerativeAI(
        model=model, google_api_key=key, temperature=0,
        timeout=45, max_retries=0,
    )
    schema_model = llm.with_structured_output(DraftRequest)

    class Extractor:
        def invoke(self, message: str) -> DraftRequest:
            # Do not fill missing fields; the prototype asks for a new complete message.
            prompt = [
                ("system", "You extract a fictional boutique DRAFT REQUEST, not a paid order. "
                 "Extract only facts clearly present in the customer's message. "
                 "Never invent names, dates, quantities, variants, urgent flags, or product names. "
                 "The only catalogue entries are cotton kurti, linen dupatta, silk scarf, "
                 "basic blouse stitching. If essential fields are missing or the item "
                 "is unsupported, fail extraction instead of guessing. "
                 "Mark urgent true only if explicitly stated; other missing detail notes empty. "
                 "The requested date is the customer's words, NOT a confirmed appointment."),
                ("human", message),
            ]
            result = schema_model.invoke(prompt)
            if not isinstance(result, DraftRequest):
                result = DraftRequest.model_validate(result)
            return result
    return Extractor()


def make_handoff(request: DraftRequest) -> dict:
    """Calculate price in Python, rather than asking an LLM to invent a total."""
    if not isinstance(request, DraftRequest):
        request = DraftRequest.model_validate(request)
    handoff = request.model_dump()
    handoff["demo_total_inr"] = CATALOGUE[request.item] * request.qty
    return handoff


def validate_handoff(handoff: dict) -> DraftRequest:
    expected = set(DraftRequest.model_fields) | {"demo_total_inr"}
    if set(handoff) != expected:
        raise ValueError("Handoff fields do not match the approved draft schema")
    record = DraftRequest.model_validate({k: v for k, v in handoff.items()
                                          if k != "demo_total_inr"})
    amount = CATALOGUE[record.item] * record.qty
    if type(handoff["demo_total_inr"]) is not int or handoff["demo_total_inr"] != amount:
        raise ValueError("Handoff demo total does not match Python catalogue calculation")
    return record


def request_id(handoff: dict) -> str:
    record = validate_handoff(handoff)
    canonical = json.dumps(record.model_dump(), ensure_ascii=False, sort_keys=True)
    return "loomora-" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


def save_approved_demo_draft(handoff: dict, path: str | Path = "data/approved_demo_drafts.csv") -> str:
    """Append an explicitly approved fictional draft; NOT a real order.

    Single-process demo idempotency check. No concurrency/transaction guarantee;
    leave external storage integrations for a future, separately approved project.
    """
    record = validate_handoff(handoff)
    identifier = request_id(handoff)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        with target.open("r", newline="", encoding="utf-8") as f:
            if any(row.get("request_id") == identifier for row in csv.DictReader(f)):
                return f"ALREADY_RECORDED_DEMO: {identifier}"
    row = dict(record.model_dump())
    row.update(request_id=identifier, demo_total_inr=handoff["demo_total_inr"],
               status="owner_approved_demo_draft")
    exists_and_nonempty = target.exists() and target.stat().st_size > 0
    with target.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HEADERS)
        if not exists_and_nonempty:
            writer.writeheader()
        writer.writerow(row)
    return f"RECORDED_DEMO_DRAFT: {identifier}"
