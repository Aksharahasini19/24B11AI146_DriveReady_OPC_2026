# Day 08 experiment results — observed local execution

**Project:** Loomora AI, Gemini + LangGraph multi-agent supervisor.  
**Date:** 2 December 2026. **Evidence:** Student-provided `day08_offline_actual_results.csv` plus VS Code terminal screenshots shared in the workshop conversation. The CLI and Gemini execution were performed on the student's Windows laptop, not re-run on GitHub.

## Verified offline results

- **Automated tests:** `18 passed in 14.50s`, from the student's VS Code pytest output.
- **Six-case offline supervisor test:** **6 PASS / 0 FAIL**, recorded in the accompanying CSV:

| Case | Actual scenario | Expected branch | Result |
|---|---|---|---|
| T01 | Customer FAQ | Sales only | PASS |
| T02 | Owner marketing request | Draft only | PASS |
| T03 | Complete demo request | Human-approval `interrupt` before any write | PASS |
| T04 | Owner says no | Decline and no write | PASS |
| T05 | Owner says yes | Operations and one demo draft row | PASS |
| T06 | Ambiguous approval | Decline; no extra row | PASS |

These six are controlled offline demonstrations, **not live Gemini quality scores**.

## Additional demonstrations

- **Local catalogue price:** 2 cotton kurtis × INR 799 = **INR 1,598**, verified with a local Python command, without Gemini.
- **Loop protection:** An intentionally broken supervisor↔sales graph raised a safely caught `GraphRecursionError`. The CLI printed `PASS: GraphRecursionError safely stopped the intentionally broken loop.` It also reported that the production graph was unchanged and no invoice, order, or CSV was written by this isolated exercise.
- **Live supervisor routing:** The real Gemini supervisor selected `sales` for `What is the price of 2 cotton kurtis?`, as seen in the terminal trace.
- **Live Sales final answer:** **NOT VERIFIED**. A later Gemini API request received `504 Gateway Timeout`, leading to `GoogleAPIError`; the user retried the pricing request once with the same problem. We do **not** count the live Sales answer as a pass.
- **Live Marketing and owner-approved Operations:** No successful live outputs were provided for Day 08. Do not infer that they passed from the offline cases.

## Safety and reproducibility

Day 08 is a fictional boutique training prototype, not a connected retail system. Save actions require explicit owner approval; Marketing drafts are not posted automatically. Do not commit `.env`, any private Gemini key, `team.log`, the `.venv` environment, local order/draft rows, Chroma files, or session databases. The previous Gemini API key was visible in an earlier screenshot and **should be revoked and replaced**.

**Next run:** After API availability improves, test live Sales, owner Marketing, and a fresh fictional order via the owner-approval path. Keep their results separate from the existing six offline fixture tests.
