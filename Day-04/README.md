# Loomora AI — Day 04 | Tools, Structured Output & Google Sheets

DriveReady OPC 2026 learning project, adapted from the faculty Day 4 materials for a **fictional fashion boutique**. Uses **Google Gemini 3.1 Flash-Lite**, LangChain tools, Pydantic and optional Google Sheets for human-approved *demo drafts*.

## What the project demonstrates

- Python `@tool` functions: `get_price` calculates example INR totals; `is_available` checks **demo catalogue membership**, never real stock.
- A LangChain `create_agent` calling tools and printing its trace.
- `DraftRequest` validation and extraction of customer draft requests via Pydantic.
- Seventeen-agent-case CSV evaluation, five structured extraction fixtures and a descriptive-versus-vague tool naming experiment.
- Optional Google Sheets integration: **explicit exact-record human confirmation before any write**. No automatic retry of an uncertain write.
- Twenty fictional facts in `business_facts.txt` to carry into Day 05.

## Run in Google Colab

1. Open `Loomora_AI_Day_04.ipynb` in Colab. Add `GEMINI_API_KEY` to **Secrets** and enable notebook access. Never commit the actual key.
2. Run cells in order to install dependencies, write `task.py`, create fixtures, import `task`, initialize Gemini and run the agent trace.
3. Run the extraction, evaluation and naming cells as quota permits. Test CSVs are written under the runtime's working directory. To avoid overwriting previous evidence, download completed result files and optionally back them up to Google Drive.
4. Google Sheets is **optional** and requires separate Google account authorization. Use only fictional names. Type `SAVE` only after reviewing the exact demo draft.

## Submission evidence

- `day04_agent_results.csv` is the **actual supplied output**: **10 PASS, 6 FAIL, 1 Gemini 503 ERROR** across 17 cases. See `EXPERIMENT_RESULTS.md` for nuances.
- The submitted notebook is the **corrected 503-handling source notebook**, not a representation of a complete successful rerun of all sections.
- Structured-output and naming result CSVs were not supplied; no scores are fabricated.
- The original locally observed partial baseline is described in `BASELINE_RESULTS.md`.

## Files

`Loomora_AI_Day_04.ipynb`, `task.py`, `tests.csv`, `structured_output_tests.csv`, `business_facts.txt`, `README.md`, `BASELINE_RESULTS.md`, `EXPERIMENT_RESULTS.md`, `day04_agent_results.csv`.
