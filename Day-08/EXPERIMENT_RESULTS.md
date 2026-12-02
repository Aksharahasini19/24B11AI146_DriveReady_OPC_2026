# Day 08 — observed VS Code results and final fix

**Project:** Loomora AI, fictional fashion boutique, Python 3.12 / LangGraph / Gemini.
**Date:** 2 December 2026.
**Evidence:** Local VS Code terminal screenshots and user-supplied `day08_offline_actual_results.csv`.
Results below were observed on the student's computer, not re-executed by GitHub.

## Verified automated tests
- Original project: **18 passed in 14.50s**.
- Final patched project: **25 passed in 2.13s** (18 existing tests plus 7 text/marketing regression tests).
- The final count is from the actual screenshot; it is *not* a claim that live Gemini was tested by pytest.

## Offline supervisor cases
`day08_offline_actual_results.csv` records **6 PASS / 0 FAIL**:
- T01 — Customer FAQ routes to Sales only.
- T02 — Owner marketing request produces a draft only.
- T03 — Complete request pauses at owner approval before any write.
- T04 — Owner declines: no write.
- T05 — Owner approves: Operations records exactly one demo draft.
- T06 — Ambiguous approval is declined and creates no extra row.
These use controlled offline fixtures, not Gemini calls.

## Additional observed demonstrations
- **Local pricing:** `What is the price of 2 cotton kurtis?` routed Supervisor → Sales → FINISH, answered **INR 1,598**, no Gemini API call. Demonstrated after the first fix.
- **Loop safety:** `run_loop_safety_demo.py` caught the intended `GraphRecursionError` and reported no write.
- **Gemini Marketing, before the final patch:** one live caption was successfully generated after transient `504` responses, but the terminal printed raw LangChain content blocks and provider metadata. This *formatting bug* motivated the final patch.
- **Final Marketing regression:** the patched application routed a known-product owner Instagram request to Marketing and returned a readable, clearly marked **OFFLINE TEMPLATE DRAFT**. The student confirmed `Completed roles: marketing`. This did **not** call Gemini or publish anything.
- **Live owner-approved Operations:** Gemini recovered from a temporary `503` and completed Sales → owner interrupt → Operations → FINISH for one **fictional** linen dupatta request. The owner typed `yes`. The terminal showed **`RECORDED_DEMO_DRAFT`** and a fictional invoice preview of **INR 399**. The user verified the locally recorded single Mira row. Actual store stock, bookings, and payment were not involved.
- **Server instability:** Live Gemini requests previously encountered `503 Service Unavailable` and `504 Gateway Timeout`. The local routes and bounded retries reduce exposure but do **not** fix Google's servers. Arbitrary free-form Gemini responses still require live API verification.

## What changed in the final patch
- `tools.py`: a model factory with bounded retry settings; local catalogue-price helper.
- `team.py`: deterministic, code-enforced routing for simple prices and `Owner:` marketing drafts; existing owner gate remains.
- `agents.py`: safe rendering of Gemini content text without `signature` or other provider metadata; local caption for known catalogue products, explicitly labelled offline; preserved Operations owner approval.
- `tests/test_marketing_fix.py`: seven additional unit tests covering content extraction, metadata suppression and no-API routing.

## Security / honest scope
The submitted repository intentionally excludes `.env`, API keys, `.venv`, `team.log`, and `data/approved_demo_drafts.csv`. The screenshot showing an earlier Gemini API key makes **revoking/rotating that key urgent**. Local `Owner:` prefix is a demonstration convention, **not authentication**; this is not a production transaction system.
