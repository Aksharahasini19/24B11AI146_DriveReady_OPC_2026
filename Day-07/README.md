# Loomora AI — Day 07: VS Code, hand-offs and owner approval

**DriveReady OPC 2026 • Level 3 • fictional fashion boutique**

Adapted from the supplied Day 7 faculty tutorial. Keeps the **Gemini 3.1 Flash-Lite** workflow and Day 04 boutique demo prices while moving from Google Colab to **VS Code on Windows**. This exercise deliberately implements the **four-node owner-approval subgraph**; the Day 06 FAQ/router and Day 05 RAG code remain in their earlier folders and will be combined with a supervisor in Day 08.

## What happens

1. **Sales & Support** uses Gemini structured extraction and a Pydantic `DraftRequest` to produce a fixed hand-off; Python computes the demo amount.
2. **Owner approval** calls LangGraph `interrupt()` before any write, displaying customer name, item, quantity, requested date, urgency and amount.
3. **Operations** validates the hand-off again and logs one owner-approved **fictional draft** to `data/approved_demo_drafts.csv` only after an exact owner `yes`.
4. **Decline** produces a polite reply without creating or modifying a CSV.

Nothing here constitutes real orders, reservations, online payments or a boutique stock system. Even an owner-approved CSV draft is not a confirmed booking.

## Windows / VS Code — do this in order

1. Download the ZIP and extract it. In VS Code choose **File → Open Folder** and select `Day-07` (the folder containing `app.py`). Ensure [Python](https://www.python.org/downloads/) is installed.
2. In VS Code select **Terminal → New Terminal** (PowerShell). Run:

   ```powershell
   py -3 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   Copy-Item .env.example .env
   notepad .env
   ```

   Put your actual Gemini key **only in `.env`** and save. Do not paste your key into chat, notebook outputs, screenshots or GitHub. `.gitignore` excludes `.env` and `.venv`.

3. Run the no-quota checks first:

   ```powershell
   .\.venv\Scripts\python.exe -m pytest -q
   .\.venv\Scripts\python.exe run_offline_demo.py
   ```

   The script creates `day07_offline_actual_results.csv` **after executing** six actual LangGraph scenarios with fixture-based extraction. The file is not pre-filled in this package.

4. Run the live Gemini owner-approval CLI:

   ```powershell
   .\.venv\Scripts\python.exe app.py
   ```

   Example: `Demo Asha wants 2 cotton kurtis on 24 December, not urgent.` The program displays the typed draft. **Type `yes` only if you approve this exact fictional draft.** Check `data/approved_demo_drafts.csv`. Try a different valid draft and reply `no`; that must **not** increase the number of rows. Try `3 donuts for Friday` or missing details; extraction should reject them before owner approval.

5. To check GitHub safety before committing, run `git status --short --ignored`. `.env`, `.venv` and `data/*.csv` must be ignored; only `.env.example` (no key) is public. Do not upload `data/approved_demo_drafts.csv` if it includes any real names.

**If VS Code PowerShell blocks virtual environment activation:** the commands above call `.venv\Scripts\python.exe` directly, so activation is not necessary. To choose the interpreter for editor hints, use Ctrl+Shift+P → **Python: Select Interpreter** → `.venv`.

## Project files

| File | Purpose |
|---|---|
| `tools.py` | Day 04 fictional catalogue, Pydantic draft, Gemini extractor, safe CSV write |
| `graph.py` | TypedDict state, four nodes, conditional edges and `InMemorySaver` |
| `app.py` | Owner-only terminal yes/no gate, one thread per request |
| `run_offline_demo.py` | Produces real local no-quota Day 07 evidence CSV |
| `tests/` | Approval yes/no, invalid requests, data isolation, price tests |
| `requirements.txt` | Python libraries for VS Code |
| `.env.example` | Empty Gemini key template; copy to private `.env` |
| `.gitignore` | Excludes secrets, virtual environment, demo customer CSVs |
| `workflow.mmd` | LangGraph diagram in Mermaid |
| `OWNER_APPROVAL.md` | Invariant explanation and security limitations |
| `VS_CODE_SETUP.md` | Detailed beginner-friendly Windows guide |
| `EXPERIMENT_RESULTS.md` | No fabricated scores; record outputs when executed |

## Architecture

```mermaid
flowchart TD
    A([START]) --> S[Sales & Support: Pydantic handoff]
    S --> H{{Owner approval: interrupt}}
    H -->|yes| O[Operations: record demo draft]
    H -->|no| D[Decline without write]
    O --> E([END])
    D --> E
```

`thread_id` and `InMemorySaver` support pausing within the **current Python process**. They **do not survive VS Code process restarts**. This is a classroom demonstration, not a durable production workflow.

## Day 08 roles preview

- **Marketing:** prepares fictional boutique campaign ideas and social posts for review, never posts without approval.
- **Sales & Support:** talks to customers, answers catalogue/policy FAQs, and extracts complete demo draft requests.
- **Operations:** checks owner-approved hand-offs and logs demo drafts; never makes payment, inventory or delivery claims.

## Test evidence

Run the commands above and preserve **actual** output. No live Gemini, LangGraph or pytest execution outcomes are claimed by this source-only package. Local static/Pydantic checks performed during package preparation are described in `EXPERIMENT_RESULTS.md`.

## Faculty reference

The instructor provided a Sweet Crumbs/Groq `code.zip` sample. See [`FACULTY_ZIP_ALIGNMENT.md`](FACULTY_ZIP_ALIGNMENT.md) for the file-by-file mapping and why its `.env`, `credentials.json`, and Windows virtual environment must not be copied into GitHub.

## Execution and submission results — 2 December 2026

Actual Windows VS Code execution: **21 pytest tests passed**, **6/6 offline owner-gate cases passed**, and live Gemini manual checks successfully declined one fictional draft and recorded one approved draft. See `EXPERIMENT_RESULTS.md` and `day07_offline_actual_results.csv`. No real orders, live inventory, or payments are connected. Do not commit `.env` or local `data/approved_demo_drafts.csv`.
