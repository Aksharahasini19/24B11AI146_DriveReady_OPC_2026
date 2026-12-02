# Loomora AI — Day 08: An AI workforce with a Supervisor

A **fashion boutique** adaptation of the faculty's Sweet Crumbs bakery Day 08 code and tutorial. It carries forward the verified Day 07 fictional draft schema/prices, owner `interrupt()` gate and local approved-demo logging. Uses Gemini; faculty reference uses Groq.

## Files and responsibilities
- `tools.py` — fictional boutique catalogue, strict Pydantic draft validation, owner-approved local CSV recorder, three Sales tools, optional sourced Chroma knowledge search.
- `agents.py` — Sales & Support, Marketing draft, owner approval interrupt, Operations, decline.
- `team.py` — shared state, structured-output supervisor, code-first safety rules, LangGraph loop.
- `app.py` — VS Code terminal runner, explicit owner response, recursion limit 15, safe `team.log` output.
- `business_facts.txt` — the exact 20 synthetic Day 05 facts.
- `ROLE_CARDS.md`, `workflow.mmd` — faculty-required three role cards, state contract, graph diagram.
- `tests/`, `run_offline_demo.py` — no-Gemini tests and 6-case results CSV.
- `run_loop_safety_demo.py` — **isolated**, deliberately broken supervisor loop with recursion_limit=6; no real app safety rules are disabled.
- `requirements-rag.txt` — optional persisted Chroma semantic RAG setup.
- `VS_CODE_SETUP.md` — Windows instructions.

## Day 08 requirements
1. Marketing drafts owner social posts; **no public posting**.
2. Sales answers customer FAQs/prices and extracts complete draft details using structured Gemini output; **no save tool**.
3. Operations saves a fictional record and displays **invoice preview** only after the exact owner gate.
4. Supervisor returns after every specialist; code prevents loops and unsafe steps; model only helps decide initial worker.
5. Logs never include API keys or full raw messages.
6. The example is not a production store, payment service, authenticated owner console, real quote, shipping provider or actual order.

## Evidence and GitHub
Run `python -m pytest -q` and `python run_offline_demo.py` locally. Save the generated `day08_offline_actual_results.csv` before updating `EXPERIMENT_RESULTS.md` with **actual** results. Never invent model test scores. Upload only safe source/doc files and results. **Never** commit `.env`, `.venv`, `team.log`, or local customer draft CSVs. This zip is not yet committed to GitHub.

## Chroma optional
`USE_CHROMA=0` (default) searches the sourced facts with simple keyword overlap; this is **not vector RAG**. For the faculty's persistent semantic RAG exercise, run `pip install -r requirements-rag.txt`, change `USE_CHROMA=1`, and test a policy question. It stores vectors in `data/chroma/`, downloading a model on first use. If Chroma cannot run, a lexical fallback uses the same approved facts. Never interpret a retrieved fact as authority for a real-world promise.


## Observed local tests — 2 December 2026

The Windows VS Code run had **18 passing pytest tests** and **6/6 passing offline supervisor tests**. The local price and recursion-limit exercises passed. A live Gemini supervisor correctly routed a pricing request to Sales, but the Sales answer hit a `504 Gateway Timeout` and remains **unverified**. See `EXPERIMENT_RESULTS.md` and the actual `day08_offline_actual_results.csv`. This repository intentionally excludes private API keys and locally recorded demo drafts.

## Final Day 08 fix — verified 2 December 2026

The final patch adds safe local routes for known catalogue prices and owner-requested product captions, safe Gemini text-block extraction, and bounded retry settings. On Windows VS Code, **25 pytest tests passed in 2.13 seconds**. The six original offline supervisor cases remained PASS. The terminal also demonstrated a clean *offline template* Marketing draft, and earlier a live owner-approved fictional Operations draft. Read `EXPERIMENT_RESULTS.md` for the distinction between offline tests and live Gemini service availability.

**No source code in this repository contains a key.** `.env`, local approved-demo customer records, and logs are intentionally excluded.
