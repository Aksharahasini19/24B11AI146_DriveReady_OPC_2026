# Day 05 — Actual observed Colab execution

**Source:** Executed `Loomora_AI_Day_05.ipynb`, retrieved from the owner's connected Google Drive (last modified 2026-12-02). This file preserves the notebook outputs as saved in Drive.

## Confirmed demos
- Python offline checks **PASSED** (20 business facts, chunking, Day 04 tools and the draft-write approval gate).
- ChromaDB successfully **indexed 20** synthetic business facts; `search_faq` returned sourced snippets.
- Gemini model **gemini-3.1-flash-lite** initialized; tools listed as `get_price`, `is_available`, `search_faq`, `log_request`.
- `InMemorySaver` and `thread_id` enabled; the two-customer conversation demonstration ran and an agent tool trace was printed.
- Sheet attached: **False**. This run did **not** write a real Google Sheet.

## Actual evaluations
| Experiment | Observed | Remaining |
|---|---|---|
| Agent evaluation, 14 cases | **2 PASS, 0 FAIL, 1 API ERROR** | 11 not yet attempted and 1 API-error case to retry |
| Seven-turn memory evaluation | **Not run** | 7 turns |
| Local checks | **PASSED** | None |

The notebook's evaluation cell has a per-run case cap and exited early when a Gemini API error was encountered; the fact that every notebook cell has an execution count does not mean the evaluations are complete.

The runtime-generated `/content/day05_agent_results.csv` was **not stored in connected Google Drive** and is **not included** here. Its status summary is preserved in the executed notebook. No missing raw CSV, test outcomes or results have been invented.

## Caveats
A pip dependency resolver warning was shown during installation, although subsequent demonstrations executed. RAG retrieval can return imperfectly relevant passages (e.g., an advance-payment query also retrieved the 72-hour notice). Review outputs before claiming production correctness.
