# Day 06 — Loomora AI: Workflows, Planning and LangGraph

DriveReady OPC 2026 · Level 3, Session 1. Adapted from the faculty **Day 6 · Workflows, planning and LangGraph** lesson to the fictional Loomora AI fashion-boutique project. This builds directly on the *user's actual* Day 4 tool code and Day 5 Chroma RAG knowledge.

## New abilities

- **Plain Python router**: Gemini Pydantic `Intent` chooses one of `faq`, `order`, `other` and an `if/elif/else` selects the handler.
- **LangGraph router**: `LoomoraState` TypedDict, `START -> classify`, three conditional edges, agent nodes, `END`.
- **Specialists**: `faq` gets `get_price`, `is_available` and Day 5's `search_faq` retrieval. `order` gets `get_price` and read-only `preview_draft` only. `other` sends a deterministic polite reply without an LLM call after classification.
- **See the flow**: `graph.get_graph().draw_mermaid()`, optional PNG rendering and `graph.stream(..., stream_mode='updates')` trace.
- **Test and evaluate**: 3-branch mock test without Gemini quota; 12 staged real-agent cases with resumable atomic CSV checkpoints. Detect rate limits, stop that batch and preserve results.

## Quick start in Google Colab

1. Open `Loomora_AI_Day_06.ipynb`. No ZIP upload is needed when the linked Day 05 GitHub assets are online; the setup cell downloads the verified `Day-05/task.py`, `Day-05/day04_base.py`, and `Day-05/business_facts.txt` into `/content/`.
2. Run installation and downloads, then run the notebook's embedded `%%writefile task.py` cell. Set `GEMINI_API_KEY` in Colab **Secrets** (not in code or GitHub). Use the same `gemini-3.1-flash-lite` default model as Day 5.
3. Run `task.offline_checks()` first. This has no Gemini requests and tests all three branches plus the *never save* rule.
4. Initialize Chroma, Gemini, classifier and the focused agents. First Chroma use may download an embedding model. It consumes *no Gemini quota* to index the 20 facts.
5. See Mermaid, stream each branch. The live demo runs 3 model classifications plus the two agents; stop if you encounter a 429/503 error.
6. Mount Google Drive in the evaluation section. Run `task.evaluate(...)` with `max_new=3` repeatedly to reach 12/12; **PASS/FAIL stay saved**. Check `EXPERIMENT_RESULTS.md` and update it with real results only. Do not rerun all cells needlessly.
7. Download the *executed* notebook and the real results CSV from Google Drive when submitting.

## Repository files

- `Loomora_AI_Day_06.ipynb` — executable self-contained Day 06 **code**, importing Day 05 dependencies directly from your GitHub repo
- `task.py` — standalone graph/router and evaluation implementation
- `tests.csv` — 12 customer cases across all three branches
- `workflow.mmd`, `WORKFLOW.md` — graph diagram and code-to-workflow mapping
- `OWNER_APPROVAL.md` — safety checkpoints for Day 07
- `PLANNING_EXPERIMENT.md` — observable techniques and example
- `EXPERIMENT_RESULTS.md` — real partial results (3 PASS; 9 unattempted)
- `requirements.txt` — dependencies

## Limitations / safety

**This is a learning prototype, not a real store.** All products, prices and customer names are synthetic. There are no connected payment, real inventory, order booking or delivery tools. Day 6 has **no writable Google Sheets tool**, even if the Day 5 code includes approval-gated logging; owner approval is only planned for Day 7. The independent branches **do not remember previous turns** in this Day 6 workflow; the faculty explicitly adds graph checkpointer / owner approval on Day 7. The model must not claim actual booked or saved requests.

## Source materials

Faculty Day 6 HTML tutorial (Workflows, planning and LangGraph). Continue from Day 5 business facts, retrieval and Day 4 price tools. See LangGraph docs for StateGraph and streaming updates.

## Actual Colab submission status (2026-12-02)

The saved notebook ran its setup, offline tests and Chroma indexing. The live routing demos encountered temporary Gemini 503 errors. The included `day06_actual_results.csv` records 3 PASS cases out of 12; the remaining 9 cases were not yet attempted. Reuse the Google Drive checkpoint in the notebook to continue the evaluation without overwriting earlier results.
