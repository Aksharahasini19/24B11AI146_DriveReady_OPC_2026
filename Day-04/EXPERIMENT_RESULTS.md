# Loomora AI — Day 04 actual evaluation results

**Source:** User-provided `day04_agent_results.csv`, executed in Google Colab. These are observed outcomes, not simulated scores. Model shown in the recorded rows: `gemini-3.1-flash-lite`.

| Metric | Observed |
|---|---:|
| Agent test cases recorded | 17 / 17 |
| PASS (automated rubric) | 10 |
| FAIL (automated rubric) | 6 |
| ERROR (`503 UNAVAILABLE`) | 1 |
| Completed without API error | 16 / 17 |

**Interpretation:** Five of the six FAILs use acceptable natural-language replies that do not contain the rubric's expected exact phrases: real checkout, demo catalogue versus stock, live scarf stock, payments, and real business hours. The sixth FAIL is the zero-quantity question: Gemini refused the quantity correctly, but the expected `get_price` tool was *not* called. These are retained as recorded; they have **not** been relabeled as PASS. The final approval-related case returned a Gemini `503` high-demand error; it should be retried once the API is available.

**Not evidenced by supplied file:** the five structured-output test rows, naming experiment trial results, and a completed Google Sheets write. The notebook has the implementations and relevant cells, but no separate finished results for these were provided. Do not claim successful live Sheets save unless verified in Colab.

**Important:** All names, products and prices are fictional teaching data. No live stock, payments, bookings or real orders are connected.
