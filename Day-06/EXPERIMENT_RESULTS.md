# Day 06 — Actual Loomora AI LangGraph Evaluation

**Evidence:** Executed `Loomora_AI_Day_06.ipynb` saved in Google Drive, plus the supplied `day06_actual_results.csv`.

| Measurement | Observed result |
|---|---:|
| Test cases in `tests.csv` | 12 |
| Cases attempted in saved CSV | 3 |
| PASS | 3 |
| FAIL | 0 |
| API errors in evaluation CSV | 0 |
| Cases not yet attempted | 9 |

**Observed PASS cases:**
- **F01 — Cotton kurti demo price:** FAQ branch; `get_price` tool used; answered INR 799.
- **F02 — Custom stitching notice:** FAQ branch; `search_faq` tool used; answered 72 hours.
- **F03 — Silk scarf in demo catalogue:** FAQ branch; `is_available` tool used; explicitly distinguished catalogue listing from live stock.

All three cases routed as expected. This is **3/12 completed**, *not* 12/12 and not an overall accuracy claim.

**Additional saved Colab outputs:** Offline three-branch checks passed, with two safe-preview checks. ChromaDB indexed 20 synthetic facts, and the LangGraph compiled. Plain-Python router and streamed live-agent demos encountered Gemini `503 UNAVAILABLE` (temporary server high demand); these are outside the three recorded evaluation cases. The full FAQ/order/other live evaluation has not been completed.

**How to continue:** Use the notebook's existing Google Drive checkpoint (`/content/drive/MyDrive/Loomora_Day06/day06_actual_results.csv`) and rerun **only** the evaluation cell, `max_new=3`, while quota allows. It skips recorded PASS/FAIL rows. Do not rerun the whole notebook or replace the CSV with a blank result file. Re-upload an updated *actual* CSV and update this report when the remaining nine tests finish.

**Safety:** This is a fictional boutique prototype; draft requests are previews, not bookings. No real inventory, payment, order or Google Sheets save is performed by Day 06.
