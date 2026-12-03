# Loomora Day 09 — Windows VS Code setup (start here)

**Works with:** Python 3.12, VS Code, personal Telegram account. Requires a separate fresh Gemini API key. This is a fictional demo, not a commercial ordering system.

## A. Open the correct folder
1. Download the Day 09 ZIP and right-click → Extract All.
2. VS Code → File → Open Folder → **inner `Day-09`**, containing `bot.py` and `requirements.txt`.
3. Terminal → New Terminal (Command Prompt). The terminal path should end with `Day-09`.

## B. Create environment and install
```bat
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
set PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe run_day09_offline_demo.py
```
If you opened an outer folder, use `cd Loomora_AI_Day09\Day-09` first and adjust `.venv` relative paths, or reopen the inner folder as recommended.

## C. Keep credentials private
```bat
copy .env.example .env
notepad .env
```
Fill **your own fresh** `GEMINI_API_KEY` and Telegram bot token. Do NOT use or upload faculty's `.env` or another person's Telegram token or Google service account credentials.
The earlier Day 07 Gemini key appeared in a screenshot. **Revoke it and generate a new one before using Day 09.**

## D. Create YOUR Telegram bot
1. In Telegram search official verified `@BotFather` → `/newbot`.
2. Choose bot display name, e.g. `Loomora AI Demo`; username must end in `bot`, e.g. `loomora_training_2026_bot` (subject to availability).
3. Copy the BOT TOKEN into your private `.env` (`TELEGRAM_BOT_TOKEN=...`). **Never share it in chat/screenshots/GitHub.**
4. Keep `OWNER_CHAT_ID=0` initially in private `.env`. Start the bot with `bot.py`, open it from **your own Telegram account**, and send `/myid`. Stop it with Ctrl+C; then replace `OWNER_CHAT_ID=0` with **your own exact user ID** and restart. When the ID is zero, approval is blocked and nothing can be saved via Telegram.
5. Test `/start`; a sample price enquiry, and a complete **fictional** draft. A completed draft should trigger Telegram approval buttons to the owner, not automatic recording.

## E. Run
```bat
.\.venv\Scripts\python.exe bot.py
```
- Send price: `What is the price of 2 cotton kurtis?` → demo total INR 1598.
- Send marketing request from the *owner* Telegram account: `Write an Instagram caption for cotton kurtis and silk scarves` → draft only.
- Send from a separate *customer* account: `Demo Mira wants 1 linen dupatta on 29 December, not urgent.`
- Owner receives approve/decline buttons. Test decline first, then a separate approved fictional draft.
- Ensure no recorded data on decline, and one local `data/approved_demo_drafts.csv` row on approval.

**Warning:** If you test with the same Telegram account as both owner and customer, every message is treated as owner-authorized for Marketing. Use two Telegram accounts for the full role-security demo. The training bot supports private chats only.

## F. Optional Google Sheets — leave OFF until tested
1. Create your own Google Cloud project; enable Google Sheets API **and** Drive API.
2. Create a service account, download its JSON key locally as `credentials.json` inside `Day-09`. Never commit or share it.
3. Create a *test-only* Google Sheet with columns:
   `request_id, customer_name, item, qty, requested_date, urgent, notes, demo_total_inr, status`.
4. Share the Sheet as Editor with the service account `client_email` from JSON.
5. Set `SHEET_ID=...`, `GOOGLE_SERVICE_ACCOUNT_FILE=credentials.json`, and only then `ENABLE_GOOGLE_SHEETS=1` in your PRIVATE `.env`.
6. First use fabricated demo data. Check the sheet after every attempt. The adapter first records locally then mirrors to the sheet. A failed mirror is *not* automatically replayed.

## G. Optional Gmail owner-only notification — leave OFF until tested
1. Use your own Gmail with 2-Step Verification. If Google allows it, create an App Password at `https://myaccount.google.com/apppasswords`.
2. In private `.env`: `GMAIL_ADDRESS=...`, `GMAIL_APP_PASSWORD=...`, `OWNER_EMAIL=...`.
3. Set `ENABLE_GMAIL=1` only when you understand emails are actually sent to OWNER_EMAIL after approval.
4. Verify both email and local CSV. Some accounts cannot use App Passwords. Do not substitute your regular Google password.

## H. Safety / troubleshooting
- Do not use a real customer's data or process real payments or bookings.
- `503/504` Gemini: temporary API overload/timeout; do not repeatedly replay approved requests.
- `Unauthorized/InvalidToken`: check your own BotFather token privately.
- `Conflict: terminated by other getUpdates request`: only run one `bot.py` process for that token.
- `/myid` doesn't work: send it via **private chat** with your bot; check that bot.py is running.
- Restarting clears pending approval buttons (`InMemorySaver`); old buttons fail closed.
- After a failed Sheets/Gmail write, compare local CSV and remote records manually; no automatic retries.
- Never screenshot `.env` or `credentials.json`.
- Your Day 08 project remains untouched. Run Day 09 as a separate folder.
