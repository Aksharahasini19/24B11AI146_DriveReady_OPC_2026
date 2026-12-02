# Day 07 — Verified execution results

**Project:** Loomora AI — fictional fashion boutique using LangGraph and Gemini.
**Date:** 2 December 2026. **Evidence:** User-executed VS Code terminal screenshots, uploaded `day07_offline_actual_results.csv`, and inspected local `approved_demo_drafts.csv`.

## Automated tests

- `pytest -q` with optional pytest-plugin autoload disabled: **21 passed in 15.46 seconds**, as shown in the user's terminal screenshot.
- The earlier `langsmith` auto-plugin import was blocked by Windows Application Control on `_uuid_utils`. Setting `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` within Command Prompt allowed pytest to run. The security policy was not disabled.
- These counts are the user's actual local execution, not a test rerun on GitHub.

## Six offline fixture-controlled approval tests

| Case | Scenario | Actual | New rows | Status |
|---|---|---|---:|---|
| T01 | Explicit yes | approved | 1 | PASS |
| T02 | Explicit no | declined | 0 | PASS |
| T03 | Unsupported item | validation_error | 0 | PASS |
| T04 | Zero quantity | validation_error | 0 | PASS |
| T05 | Missing requested date | validation_error | 0 | PASS |
| T06 | Ambiguous approval | declined | 0 | PASS |

**Total: 6 PASS / 0 FAIL.** The verbatim source evidence is in `day07_offline_actual_results.csv`. These tests use fixtures, so they do **not** measure the quality of Gemini's output.

## Live Gemini and owner-gated LangGraph manual checks

1. A fictional **Demo Asha** request for two cotton kurtis, requested for 24 December, reached `OWNER APPROVAL REQUIRED` with example total **INR 1,598**. The owner entered `no`; terminal audit reported **`DECLINED_NOT_SAVED`**.
2. A fictional **Demo Ravi** request for one silk scarf, requested for 26 December, reached the approval prompt with example total **INR 599**. The owner entered `yes`; terminal audit reported **`RECORDED_DEMO_DRAFT`**.
3. The user opened the local `data/approved_demo_drafts.csv` and verified a single approved **Demo Ravi** row and no Demo Asha row.

The local approved-drafts CSV is **intentionally excluded from the repository**, consistent with `.gitignore`. All data is fictional. No live inventory, paid order, confirmed booking, or real customer payment is involved.

## Security note

A Gemini API key was inadvertently exposed in a local screenshot during setup. The key **must be revoked/rotated** in Google AI Studio. `.env`, API keys, `credentials.json`, and `.venv` are not included in this submission.

## Scope

Day 07 demonstrates in-process `InMemorySaver` and an `interrupt()`/`Command(resume=...)` owner gate. Approvals cannot survive an application restart without a persistent checkpoint backend; this is a training-only prototype.
