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


# --- Day 08 additions: the Sales agent's least-privilege tools ---
import re
import logging

log = logging.getLogger("team")
FACTS_PATH = Path(__file__).with_name("business_facts.txt")

def lookup_policy(question: str, use_chroma: bool = False) -> str:
    """Return sourced demo facts. Optional persistent local vector search.

    No internet inventory, hours, shipping, payments or orders are queried.
    Missing coverage is expressly marked unconfirmed.
    """
    lines = [line.strip() for line in FACTS_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    clean = [re.sub(r"^\d+\.\s*", "", line) for line in lines]
    if use_chroma:
        try:
            import chromadb  # optional dependency; first use may download embedding model
            client = chromadb.PersistentClient(path="data/chroma")
            col = client.get_or_create_collection(name="loomora_day08_facts")
            col.upsert(ids=[f"f{i:02d}" for i in range(len(clean))], documents=clean,
                       metadatas=[{"line": i+1} for i in range(len(clean))])
            hits = col.query(query_texts=[question], n_results=3,
                             include=["documents", "metadatas"] )
            found = [f"[business_facts.txt line {m['line']}] {doc}"
                     for doc, m in zip(hits["documents"][0], hits["metadatas"][0])]
            return "\n".join(found) + "\nOnly answer if a retrieved fact directly supports it; otherwise say not confirmed."
        except Exception as exc:
            log.warning("optional Chroma unavailable (%s); using lexical facts", type(exc).__name__)
    stop = {"the","a","an","of","is","it","for","to","does","do","our","and","in","we","i","me","you","on","are","can","what","how","about","your","with"}
    query = {t for t in re.findall(r"[a-z0-9]+",question.casefold()) if len(t)>2 and t not in stop}
    synonyms = {"alter":"alterations", "alteration":"alterations", "stitch":"stitching",
                "deliver":"delivery", "delivered":"delivery", "shipping":"shipping",
                "open":"hours", "opening":"hours", "cost":"price", "stock":"inventory"}
    query |= {synonyms.get(t,t) for t in query}
    ranked = []
    for line_num, fact in enumerate(clean,1):
        words = set(re.findall(r"[a-z0-9]+",fact.casefold()))
        overlap = len(query & words)
        if overlap:
            ranked.append((overlap,line_num,fact))
    ranked.sort(key=lambda x:(-x[0],x[1]))
    if not ranked:
        return "No matching approved fictional boutique fact. Ask the owner; do not invent a policy."
    return "\n".join(f"[business_facts.txt line {line}] {fact}" for _,line,fact in ranked[:3]) + "\nOnly answer if a fact directly supports the question; otherwise say not confirmed."

def make_sales_tools():
    """Only the Sales agent gets policy and demo-catalogue tools; no save tool."""
    from langchain.tools import tool

    @tool
    def get_price(item: str, qty: int = 1) -> str:
        """Calculate a fictional INR catalogue price for an item and positive quantity."""
        item = canonical_item(item)
        if type(qty) is not int or not 1 <= qty <= 50 or item not in CATALOGUE:
            return "Unsupported item or quantity; consult the demo catalogue."
        return f"Fictional example: {qty} x {item} = INR {CATALOGUE[item]*qty}. Not a real quotation."

    @tool
    def is_available(item: str) -> str:
        """Check DEMO catalogue membership; this is not live stock availability."""
        item = canonical_item(item)
        return (f"{item} is listed in the fictional catalogue; live stock is unknown."
                if item in CATALOGUE else "Item not listed in the fictional catalogue; no live inventory.")

    @tool
    def search_faq(question: str) -> str:
        """Search sourced fictional boutique policies and limitations; never invent hours or shipping."""
        use_chroma = os.environ.get("USE_CHROMA", "0") == "1"
        return lookup_policy(question,use_chroma=use_chroma)

    return [get_price,is_available,search_faq]

def local_price_reply(message: str) -> str | None:
    """Answer ONLY unambiguous simple fictional catalogue-price questions.

    No model calls and no side effects. Other queries go through the AI agent,
    including requests that might require owner approval.
    """
    expression = (
        r"\s*(?:what(?:\s+is|'s)\s+the\s+price\s+of|price\s+of|"
        r"how\s+much\s+(?:for|are))\s+"
        r"(?:(?P<qty>\d{1,2})\s+)?(?P<item>[a-zA-Z -]+?)\s*[?.!]?\s*"
    )
    match = re.fullmatch(expression, message, flags=re.IGNORECASE)
    if not match:
        return None
    item = canonical_item(match.group("item").strip())
    if item not in CATALOGUE:
        return None
    qty = int(match.group("qty") or 1)
    if not 1 <= qty <= 50:
        return None
    total = CATALOGUE[item] * qty
    return (f"Fictional Loomora demo price: {qty} x {item} = INR {total}. "
            "Not a real quotation or live-stock confirmation.")


def make_model(temperature: float = 0.0):
    from dotenv import load_dotenv
    from langchain_google_genai import ChatGoogleGenerativeAI
    load_dotenv(override=False)
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        raise RuntimeError("Missing GEMINI_API_KEY in private .env (never commit this file).")
    return ChatGoogleGenerativeAI(model=os.environ.get("GEMINI_MODEL", MODEL),
                                  google_api_key=key, temperature=temperature,
                                  max_retries=2,timeout=75)
