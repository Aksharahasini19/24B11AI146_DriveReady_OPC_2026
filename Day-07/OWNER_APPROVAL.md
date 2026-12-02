# Human-in-the-loop — Owner approval and secure hand-off

## Two roles

**Sales & Support:** receives a customer message, extracts a `DraftRequest` with Pydantic, and hands off a Python-computed INR demo total.

**Operations:** validates the draft a second time and writes an owner-approved demo record to a local CSV; it cannot approve its own requests.

## Why the graph is safe by construction

The graph has one path to `operations`: `sales_support → owner_approval → operations`. The `owner_approval` node calls `interrupt()` and contains **no side effects before or after it**. The terminal (not the customer's message or the model) asks a human to type the explicit word `yes`. The graph sets `approved=True` only for `yes`/`y`. Every other answer routes to `decline`. Operations also checks `approved is True`, and recomputes the price and validates Pydantic fields before writing.

**Do not move `save_approved_demo_draft()` into the approval node before `interrupt()`.** LangGraph re-enters the interrupted node on resume; side effects before the interrupt can execute twice, and worse, before approval.

## Demo caveats

- `InMemorySaver` is volatile. A process restart discards pending approvals; the CSV is the only local output that persists. Never rely on this for real bookings.
- `data/approved_demo_drafts.csv` contains only synthetic sample names. It is excluded from GitHub.
- Local CSV idempotency checks use a deterministic record hash. They are not atomic or concurrency-safe, and identical legitimate repeats are treated as duplicates in this **training** model.
- The Gemini extractor may produce malformed or hallucinated fields. Pydantic validates structure; it does **not prove** an extracted detail actually appeared in a customer's message. Human review is mandatory.
- No external orders, inventory, shipments, payments, emails, or public posts are connected.
- A network/API `503` means the draft extraction failed; do not silently treat it as owner approval.

## Day 07 exercise — test both decisions

1. Run `python -m pytest -q` and `python run_offline_demo.py`. These test the actual graph with synthetic fixture extraction but no live Gemini.
2. Run `python app.py` for a complete fictional request. Choose **no** → no record.
3. Send a different complete fictional request. Choose **yes** → exactly one local record.
4. Send an unsupported item / zero quantity / missing date → reject or request details; never save.
5. Inspect `data/approved_demo_drafts.csv` and verify row counts. Do not publish real customer information.
