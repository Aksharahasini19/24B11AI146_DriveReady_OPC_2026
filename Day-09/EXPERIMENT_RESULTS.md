# Day 09 — Loomora AI results (observed on student's Windows VS Code)

**Project:** Loomora AI training-only fashion boutique, Gemini + LangGraph supervisor, Telegram owner gate, optional Sheets and Gmail.
**Date:** 3 December 2026.

## Automated and offline checks — verified in user-shared terminal screenshot

| Check | Observed |
|---|---|
| Python package verification | `pip check` returned `No broken requirements found` |
| Full pytest suite | **42 passed in 16.94s** |
| Nine-case offline adapter/identity demonstration | **9/9 PASS** |
| Offline scenario CSV | Script generated `day09_offline_actual_results.csv` on student's laptop |

The original local CSV was **not uploaded to this chat**. `day09_offline_results_screenshot_transcription.csv` contains an explicitly labelled **transcription of the nine PASS lines visible in the terminal screenshot**, *not* a claim to be the original script-produced CSV.

## Live integration verification

The following details are from screenshots and reports provided by the student; they were **not reproduced using this assistant's own Telegram, Google Cloud or Gmail accounts**.

| Component | Observed evidence | Status |
|---|---|---|
| Telegram bot startup | VS Code terminal showed `Loomora Day09 Telegram demo running` and `Application started` | Started |
| Owner identity | Telegram bot returned user's ID from `/myid`; user configured `OWNER_CHAT_ID` in private `.env` | User confirmed |
| Owner Marketing | Telegram screenshot showed a clearly labelled **OFFLINE TEMPLATE DRAFT** returned to owner | Observed |
| Owner approval buttons | User reported successful second-account approval-button test | User confirmed |
| Google Cloud API enablement | Screenshot listed Sheets API and Drive API under enabled APIs | Observed |
| Google Sheets read access | VS Code printed `CONNECTED SUCCESSFULLY`, `Sheet: Sheet1` and all nine expected headers | Observed |
| Google Sheets approved draft | User reported a new row appeared after approval, with Sheets enabled | User confirmed |
| Gmail SMTP login | VS Code printed `GMAIL LOGIN SUCCESSFUL` after authenticating with App Password | Observed |
| Gmail notification | User confirmed that the owner notification email arrived after the fictional approval workflow | User confirmed |

**Important:** Gmail SMTP authentication confirms credentials worked at the time of the test; receiving an email is separate user-reported evidence. No screenshot of the actual Google Sheets row or received email was uploaded for independent inspection. Avoid claiming stronger verification than available evidence.

## Safety boundaries

- Fictional training/demo data only; no real order, inventory, shipping, payment, booking or customer fulfilment.
- External effects require opt-in `ENABLE_GOOGLE_SHEETS=1` and `ENABLE_GMAIL=1` in a **local private** `.env`.
- Owner approval is authorized via matching Telegram user ID, not an `Owner:` string alone.
- Local CSV is the primary training record; optional Google Sheets and Gmail effects are **best-effort**, non-atomic, and not automatically replayed after errors.
- `InMemorySaver` and pending Telegram callbacks live in memory; restart clears pending requests.
- Local `credentials.json`, `.env`, Gmail App Passwords, API keys, Telegram bot tokens, and customer-draft CSV files are **not** committed to GitHub.
- The user's Telegram token was visible in an earlier screenshot; revoke it using BotFather `/revoke` and update local `.env`. Also rotate any previously exposed Gemini key.

## Remaining improvement work

Add durable checkpointing, secure error monitoring, rate limits and duplicate-reconciliation procedures before any production use. The user has completed Day 09 workshop demonstrations, not a production deployment.
