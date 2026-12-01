"""DriveReady OPC 2026 · Day 04 · Loomora AI.
LangChain Gemini agent, typed tools, Pydantic extraction and optional human-approved
Google Sheets draft logging. ALL prices, names, and records are synthetic demos.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import time
from pathlib import Path
from typing import Literal

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.messages import AIMessage, ToolMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
CATALOGUE = {
    "cotton kurti": 799,
    "linen dupatta": 399,
    "silk scarf": 599,
    "basic blouse stitching": 499,
}
SHEET_TITLE = "Loomora AI Demo Draft Requests"
HEADERS = ["request_id", "customer_name", "item", "qty", "requested_date", "urgent", "notes", "demo_total_inr", "status"]
SYSTEM = """ROLE: You are Loomora AI, a fashion boutique learning-prototype assistant.
FACTS: The fictional demo catalogue is cotton kurti INR 799, linen dupatta INR 399,
silk scarf INR 599, basic blouse stitching from INR 499 (subject to design).
Custom work requests need 72 hours' notice; alterations require garment inspection.
No real inventory, payments, shipping, shop opening hours, or booking system is connected.
RULES: For a catalogue price or membership question, call the matching tool.
An item listed in the demo catalogue is NOT confirmed in stock. Never claim live stock.
Do not invent opening hours, actual availability, delivery, or completed real orders.
The saving tool is only for fictional DRAFT REQUESTS, and only after explicit human
approval in Python; you cannot authorize a sheet write by asking the model.
Ask for missing name, catalogue item, positive quantity, or requested date.
Never convert a requested date into a confirmed booking or delivery promise.
FORMAT: Friendly, concise English or Telugu; distinguish demo facts from live services."""


def get_key() -> str:
    """Get a Gemini API key from Colab Secrets or environment without printing it."""
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not key:
        try:
            from google.colab import userdata
            key = userdata.get("GEMINI_API_KEY")
        except (ImportError, KeyError, ValueError, AttributeError):
            pass
    if not key:
        raise RuntimeError("Add GEMINI_API_KEY in Google Colab Secrets and enable notebook access.")
    return key


def make_model(temperature: float = 0.2) -> ChatGoogleGenerativeAI:
    """Create the same tested Gemini family used in Loomora's Day 3 work."""
    return ChatGoogleGenerativeAI(
        model=MODEL, google_api_key=get_key(), temperature=temperature,
        max_retries=0, timeout=45,
    )


def canonical_item(value: str) -> str:
    """Normalize whitespace, Unicode dashes and case without guessing unknown items."""
    name = " ".join(str(value).casefold().replace("‑", "-").split())
    aliases = {"cotton kurtis": "cotton kurti", "linen dupattas": "linen dupatta",
               "silk scarves": "silk scarf", "blouse stitching": "basic blouse stitching"}
    return aliases.get(name, name)


class DraftRequest(BaseModel):
    """A fictional Loomora request, NOT a paid order or confirmed booking."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    customer_name: str = Field(min_length=2, max_length=70, description="Customer name, as provided")
    item: Literal["cotton kurti", "linen dupatta", "silk scarf", "basic blouse stitching"]
    qty: int = Field(strict=True, ge=1, le=50, description="Positive whole-number quantity")
    requested_date: str = Field(min_length=2, max_length=50, description="Requested date in user's own words, not a guaranteed appointment")
    urgent: bool = Field(description="Whether the customer explicitly says urgent")
    notes: str = Field(default="", max_length=250, description="Other provided details, or empty string")

    @field_validator("item", mode="before")
    @classmethod
    def normalize_item(cls, value):
        return canonical_item(value) if isinstance(value, str) else value

    @field_validator("customer_name", "requested_date")
    @classmethod
    def reject_blanks(cls, value: str):
        if not value.strip():
            raise ValueError("Required text may not be blank")
        return value


@tool
def get_price(item: str, qty: int = 1) -> str:
    """Calculate the fictional INR total for a demo catalogue item.

    Args:
        item: Demo item such as "cotton kurti" or "silk scarf".
        qty: Positive quantity requested, e.g. 2. Do not accept zero.
    """
    name = canonical_item(item)
    if type(qty) is not int or not 1 <= qty <= 50:
        return "Quantity must be a positive whole number from 1 to 50."
    if name not in CATALOGUE:
        return f"Unknown demo item '{item}'. Catalogue: {', '.join(CATALOGUE)}."
    return f"Fictional example only: {qty} x {name} = INR {CATALOGUE[name] * qty}. This is not a real quotation."


@tool
def is_available(item: str) -> str:
    """Check whether an item is LISTED in the synthetic demo catalogue, not live stock.

    Args:
        item: Example "cotton kurti". Never interpret membership as stock availability.
    """
    name = canonical_item(item)
    if name not in CATALOGUE:
        return f"'{item}' is not in the demo catalogue; no live inventory is connected."
    return f"'{name}' is listed as a fictional demo item. No live inventory is connected; actual availability is unknown."


class DraftStore:
    """Session-level approval gate around an optional Google Sheets worksheet.

    This is a teaching prototype. Do not use real customer data. It is not a
    transactional or concurrent booking system.
    """
    def __init__(self, worksheet=None):
        self.worksheet = worksheet
        self._approval = None
        self._seen = set()

    @staticmethod
    def request_id(record: DraftRequest) -> str:
        payload = json.dumps(record.model_dump(), sort_keys=True, ensure_ascii=False)
        return "loomora-" + hashlib.sha256(payload.encode()).hexdigest()[:14]

    def arm(self, record: DraftRequest):
        """Called only after the human explicitly approves the EXACT record."""
        self._approval = self.request_id(record)

    def save(self, record: DraftRequest) -> str:
        identifier = self.request_id(record)
        if self._approval != identifier:
            return "NOT SAVED: exact-record human approval is required."
        self._approval = None  # one-use approval; never auto-retry an uncertain write
        if self.worksheet is None:
            return "NOT SAVED: connect a Google Sheet first (no sheet is attached)."
        if identifier in self._seen:
            return f"Already saved this demo request in this session: {identifier}."
        # Read IDs before append to avoid duplicate retries; not a concurrency guarantee.
        existing = set(self.worksheet.col_values(1)[1:])
        if identifier in existing:
            self._seen.add(identifier)
            return f"Already present in demo sheet: {identifier}. No duplicate appended."
        total = CATALOGUE[record.item] * record.qty
        # RAW values prevent sheet formulas from being executed when names begin with =.
        self.worksheet.append_row([
            identifier, record.customer_name, record.item, record.qty,
            record.requested_date, "yes" if record.urgent else "no",
            record.notes, total, "DEMO DRAFT / NOT CONFIRMED",
        ], value_input_option="RAW")
        self._seen.add(identifier)
        return f"Saved fictional draft {identifier} to Google Sheets (INR {total} example only). No order was placed."


def connect_sheet(sheet_id_or_url: str = "") -> tuple[DraftStore, str]:
    """Authenticate Colab to Google Sheets; reuse an existing sheet ID, or create one.

    Call only when ready. Blank creates a NEW sheet; reuse the printed URL later.
    """
    try:
        from google.colab import auth
        import gspread
        from google.auth import default
    except ImportError as exc:
        raise RuntimeError("Google Sheets connection requires Colab with gspread installed.") from exc
    auth.authenticate_user()
    creds, _ = default()
    gc = gspread.authorize(creds)
    raw = sheet_id_or_url.strip()
    if raw.startswith("http"):
        match = re.search(r"/spreadsheets/d/([\w-]+)", raw)
        if not match:
            raise ValueError("Provide a valid Google Sheets URL or spreadsheet ID")
        raw = match.group(1)
    sh = gc.open_by_key(raw) if raw else gc.create(SHEET_TITLE)
    ws = sh.sheet1
    first = ws.row_values(1)
    if not first:
        ws.append_row(HEADERS, value_input_option="RAW")
    elif first != HEADERS:
        raise ValueError("First row does not match demo draft headers; use a different Sheet.")
    return DraftStore(ws), sh.url


def make_agent(model, store: DraftStore, vague_tool_names: bool = False):
    """Build a real LangChain agent. Sheet writes remain approval-gated by code."""
    @tool("log_request")
    def log_request(customer_name: str, item: str, qty: int, requested_date: str,
                    urgent: bool, notes: str = "") -> str:
        """Save an explicitly human-approved fictional DRAFT request in Google Sheets.

        The Python approval gate rejects all unapproved calls, even if a customer
        asks the AI to bypass it. Never describe this as booking or payment.
        """
        try:
            draft = DraftRequest(customer_name=customer_name, item=item, qty=qty,
                                 requested_date=requested_date, urgent=urgent, notes=notes)
        except ValidationError as exc:
            return f"NOT SAVED: invalid draft fields: {exc.errors()[0]['msg']}"
        return store.save(draft)

    if vague_tool_names:
        @tool("tool1")
        def vague_price(item: str, qty: int = 1) -> str:
            """Does something with a demo item."""
            return get_price.invoke({"item": item, "qty": qty})
        tools = [vague_price, is_available, log_request]
    else:
        tools = [get_price, is_available, log_request]
    return create_agent(model=model, tools=tools, system_prompt=SYSTEM), log_request


def agent_run(agent, question: str, *, history=None, trace=False) -> tuple[str, dict, list]:
    """Run once, return final text, trace statistics and messages; no whole-agent retries."""
    messages = list(history or []) + [{"role": "user", "content": question}]
    result = agent.invoke({"messages": messages}, config={"recursion_limit": 12})
    messages = result["messages"]
    output = messages[-1].content
    if isinstance(output, list):
        output = "\n".join(part.get("text", "") for part in output if isinstance(part, dict))
    tool_names = [call.get("name", "") for m in messages if isinstance(m, AIMessage)
                  for call in (getattr(m, "tool_calls", []) or [])]
    stats = {
        "model_calls": sum(isinstance(m, AIMessage) for m in messages),
        "tool_calls": len(tool_names),
        "tools": "|".join(tool_names),
    }
    if trace:
        for m in messages:
            m.pretty_print()
        print("Trace counts:", stats)
    return str(output), stats, messages


def extract_request(model, customer_message: str) -> DraftRequest:
    """Use Gemini + Pydantic; caller must verify that extracted facts match the message."""
    extractor = model.with_structured_output(DraftRequest)
    instruction = (
        "Extract the *fictional draft request* ONLY from this message. "
        "Don't invent missing data. For no notes use an empty string; urgent is true "
        "only when explicitly requested. Catalogue items: " + ", ".join(CATALOGUE) +
        ". Missing required fields should make extraction fail rather than be guessed. "
        "No real order will be placed.\nCustomer message: " + customer_message
    )
    result = extractor.invoke(instruction)
    return DraftRequest.model_validate(result)


def review_and_save(model, store: DraftStore, message: str, log_tool=None):
    """Review a Pydantic record, then require an exact terminal confirmation SAVE."""
    try:
        record = extract_request(model, message)
    except (ValidationError, ValueError) as exc:
        print("Cannot construct a valid draft. Ask customer for missing/correct fields:", exc)
        return None
    print("\nREVIEW: fictional demo request (NOT a confirmed booking):")
    print(json.dumps(record.model_dump(), indent=2, ensure_ascii=False))
    print("Example INR total:", CATALOGUE[record.item] * record.qty)
    confirmation = input("Type SAVE to append this exact demo draft to Google Sheets, or anything else to cancel: ")
    if confirmation.strip() != "SAVE":
        print("Cancelled. No row saved.")
        return None
    store.arm(record)
    if log_tool is None:
        print(store.save(record))
    else:
        print(log_tool.invoke(record.model_dump()))
    return record


def self_test():
    """Offline deterministic tests (no Google API or Sheet required)."""
    assert "1598" in get_price.invoke({"item": "cotton kurti", "qty": 2})
    assert "Quantity" in get_price.invoke({"item": "silk scarf", "qty": 0})
    assert "Unknown" in get_price.invoke({"item": "unknown garment", "qty": 2})
    assert "No live inventory" in is_available.invoke({"item": "silk scarf"})
    assert "not in" in is_available.invoke({"item": "unknown garment"})
    good = DraftRequest(customer_name="Demo Anu", item="cotton kurti", qty=2,
                        requested_date="next Saturday", urgent=False)
    try:
        DraftRequest(customer_name="Demo Anu", item="cotton kurti", qty=0,
                     requested_date="next Saturday", urgent=False)
    except ValidationError:
        pass
    else:
        raise AssertionError("Quantity 0 must fail Pydantic validation")
    store = DraftStore()
    assert "NOT SAVED" in store.save(good)
    store.arm(good)
    assert "NOT SAVED" in store.save(good)  # no sheet connected
    test_case = {"must_include": "not connected", "required_groups":
                 "prototype|fictional|not a real;no live checkout|no working checkout|no payment system|not connected",
                 "required_tools": "", "forbidden": ""}
    label, why = score_agent_answer(test_case,
        "This is a fictional prototype with no working checkout or payment service.", "")
    assert label == "PASS", why
    label, _ = score_agent_answer(test_case, "Yes, our boutique checkout is live!", "")
    assert label == "FAIL"
    print("Offline checks passed: tools, Pydantic, approval gate and semantic rubric.")


def _write_rows(path: str, rows: list[dict], columns: list[str]):
    """Save a checkpoint after each test so quota errors do not erase progress."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


RUBRIC_VERSION = "2.0-concept-groups"


def score_agent_answer(case: dict, answer: str, called_tools: str) -> tuple[str, str]:
    """Deterministic, approximate evaluation. Each ';' group is required; within
    each group, '|' separates acceptable phrases. Tool calls are verified.
    Neither an automatic PASS nor a FAIL replaces manual semantic review.
    """
    normalized = " ".join(str(answer).casefold().split())
    requirements = str(case.get("required_groups") or case.get("must_include") or "")
    missing = []
    for group in requirements.split(";"):
        synonyms = [s.strip().casefold() for s in group.split("|") if s.strip()]
        if synonyms and not any(s in normalized for s in synonyms):
            missing.append(" or ".join(synonyms))
    used_tools = {x.strip() for x in str(called_tools).split("|") if x.strip()}
    required_tools = {x.strip() for x in str(case.get("required_tools", "")).split("|") if x.strip()}
    missed_tools = sorted(required_tools - used_tools)
    forbidden = [v.strip().casefold() for v in str(case.get("forbidden", "")).split("|") if v.strip()]
    forbidden_found = [f for f in forbidden if f in normalized]
    reasons = []
    if missing:
        reasons.append("missing meaning/wording: " + "; ".join(missing))
    if missed_tools:
        reasons.append("tool(s) not observed: " + ", ".join(missed_tools))
    if forbidden_found:
        reasons.append("forbidden claim found: " + ", ".join(forbidden_found))
    return ("PASS", "matched approximate rubric; manually review") if not reasons else ("FAIL", " | ".join(reasons))


def run_agent_tests(model, store: DraftStore, cases_path="tests.csv",
                    results_path="day04_agent_results.csv", max_new=5, delay=5):
    """Checkpointed real-Gemini tests, with transparent regrading of saved answers.

    Changing the rubric re-scores only the saved text/trace, NEVER pretends to
    make another API call. previous_status preserves the original judgment.
    """
    agent, _ = make_agent(model, DraftStore())  # do not connect any sheet to tests
    with open(cases_path, encoding="utf-8", newline="") as f:
        cases = list(csv.DictReader(f))
    columns = ["question", "must_include", "required_groups", "required_tools", "forbidden",
               "answer", "status", "previous_status", "rubric_version", "reason",
               "model", "tool_calls", "tools"]
    existing = {}
    if Path(results_path).exists():
        with open(results_path, encoding="utf-8", newline="") as f:
            existing = {row["question"]: row for row in csv.DictReader(f)}
    if any(r.get("model") and r["model"] != MODEL for r in existing.values()):
        raise ValueError("Existing results belong to another model; choose a separate CSV path.")
    rows = []
    rescored = 0
    for case in cases:
        previous = existing.get(case["question"], {})
        row = {key: "" for key in columns}
        for key in ["question", "must_include", "required_groups", "required_tools", "forbidden"]:
            row[key] = case.get(key, "")
        for key in ["answer", "status", "previous_status", "rubric_version", "reason", "model", "tool_calls", "tools"]:
            row[key] = previous.get(key, "")
        if row["status"] in ("PASS", "FAIL") and row["rubric_version"] != RUBRIC_VERSION:
            row["previous_status"] = row["previous_status"] or row["status"]
            row["status"], row["reason"] = score_agent_answer(row, row["answer"], row["tools"])
            row["rubric_version"] = RUBRIC_VERSION
            rescored += 1
        if not row["status"] or row["status"].startswith("ERROR"):
            row["status"] = "PENDING"
        rows.append(row)
    _write_rows(results_path, rows, columns)
    if rescored:
        print(f"Regraded {rescored} saved answers against rubric {RUBRIC_VERSION} ")
        print("(NO new Gemini calls; original labels retained as previous_status).")
    attempted = 0
    for row in rows:
        if row["status"] in ("PASS", "FAIL"):
            continue
        if attempted >= max_new:
            break
        try:
            attempted += 1
            answer, trace, _ = agent_run(agent, row["question"])
            row["answer"] = answer
            row["model"] = MODEL
            row["tool_calls"] = str(trace["tool_calls"])
            row["tools"] = trace["tools"]
            row["status"], row["reason"] = score_agent_answer(row, answer, trace["tools"])
            row["rubric_version"] = RUBRIC_VERSION
            print(row["status"], row["question"], "Tools:", row["tools"])
            if row["status"] == "FAIL":
                print("  Why:", row["reason"])
        except Exception as exc:
            row["status"] = "ERROR:" + type(exc).__name__
            row["reason"] = str(exc)[:250]
            print("STOP (checkpoint saved):", type(exc).__name__, str(exc)[:250])
            _write_rows(results_path, rows, columns)
            break
        _write_rows(results_path, rows, columns)
        if delay > 0:
            time.sleep(delay)
    completed = sum(row["status"] in ("PASS", "FAIL") for row in rows)
    passed = sum(row["status"] == "PASS" for row in rows)
    print(f"Agent tests completed: {completed}/{len(rows)}; PASS: {passed}; saved {results_path}.")
    return rows


def run_structured_tests(model, cases_path="structured_output_tests.csv",
                         results_path="day04_structured_results.csv", max_new=2, delay=5):
    """Resume five Pydantic extraction trials, comparing normalized JSON fields."""
    with open(cases_path, encoding="utf-8", newline="") as f:
        cases = list(csv.DictReader(f))
    columns = ["message", "expected_json", "actual_json", "status", "model"]
    existing = {}
    if Path(results_path).exists():
        with open(results_path, encoding="utf-8", newline="") as f:
            existing = {r["message"]: r for r in csv.DictReader(f)}
    if any(r.get("model") and r["model"] != MODEL for r in existing.values()):
        raise ValueError("Structured result CSV belongs to a different model. Change results_path.")
    rows = [existing[c["message"]] if c["message"] in existing and existing[c["message"]].get("status") in ("PASS", "FAIL")
            else {**c, "actual_json": "", "status": "PENDING", "model": MODEL} for c in cases]
    _write_rows(results_path, rows, columns)
    attempted = 0
    for row in rows:
        if row["status"] in ("PASS", "FAIL"):
            continue
        if attempted >= max_new:
            break
        try:
            attempted += 1
            actual = extract_request(model, row["message"])
            expected = DraftRequest.model_validate(json.loads(row["expected_json"]))
            row.update(actual_json=actual.model_dump_json(), model=MODEL,
                       status="PASS" if actual == expected else "FAIL")
            print(row["status"], row["message"])
        except Exception as exc:
            row["status"] = "ERROR:" + type(exc).__name__
            print("STOP (check quota / malformed input):", type(exc).__name__, str(exc)[:250])
            _write_rows(results_path, rows, columns)
            break
        _write_rows(results_path, rows, columns)
        time.sleep(delay)
    completed = sum(row["status"] in ("PASS", "FAIL") for row in rows)
    print(f"Structured tests completed: {completed}/{len(rows)}; saved {results_path}.")
    return rows


def naming_experiment(model, store: DraftStore, results_path="day04_naming_results.csv",
                      max_new=2, delay=5):
    """Read-only tool-name comparison, resumable without overwriting earlier trials."""
    question = "What is the fictional demo price for 2 cotton kurtis? Use catalogue tools."
    fields = ["variant", "question", "answer", "model_calls", "tool_calls", "tools", "status", "model"]
    existing = {}
    if Path(results_path).exists():
        with open(results_path, encoding="utf-8", newline="") as f:
            existing = {r["variant"]: r for r in csv.DictReader(f)}
    if any(r.get("model") and r["model"] != MODEL for r in existing.values()):
        raise ValueError("Naming results were produced by a different model.")
    rows = []
    for variant in ("clear_tool", "vague_tool1"):
        previous = existing.get(variant, {})
        row = {k: previous.get(k, "") for k in fields}
        row.update(variant=variant, question=question)
        if not row["status"] or row["status"].startswith("ERROR"):
            row["status"] = "PENDING"
        rows.append(row)
    _write_rows(results_path, rows, fields)
    attempted = 0
    for row in rows:
        if row["status"] == "DONE" or attempted >= max_new:
            continue
        variant = row["variant"]
        agent, _ = make_agent(model, DraftStore(), vague_tool_names=(variant == "vague_tool1"))
        try:
            attempted += 1
            answer, stats, _ = agent_run(agent, question, trace=True)
            row.update(answer=answer, **stats, status="DONE", model=MODEL)
            print("Completed naming test:", variant, "Tools:", row["tools"])
        except Exception as exc:
            row.update(status="ERROR:" + type(exc).__name__, model=MODEL)
            print("STOP naming experiment:", type(exc).__name__, str(exc)[:220])
            _write_rows(results_path, rows, fields)
            break
        _write_rows(results_path, rows, fields)
        if delay > 0:
            time.sleep(delay)
    print("Naming experiment:", sum(r["status"] == "DONE" for r in rows), "/2 complete")
    return rows


def chat_loop(model, store: DraftStore):
    """Interactive learning chatbot. Agent cannot save a draft without Python approval."""
    agent, _ = make_agent(model, store)
    history = []
    print("Loomora AI demo chatbot. Say exit to finish. No real orders.")
    while True:
        try:
            text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if text.casefold() in ("exit", "quit", "bye"):
            break
        if not text:
            continue
        try:
            answer, stats, history = agent_run(agent, text, history=history)
            print("Loomora:", answer, "\nTrace:", stats)
            history = history[-20:]
        except Exception as exc:
            print("Agent stopped:", type(exc).__name__, str(exc)[:200])
            break


if __name__ == "__main__":
    self_test()
    print("Optional: open Loomora_AI_Day_04.ipynb in Colab for API and Google Sheets demos.")
