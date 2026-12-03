# Loomora AI — Day 09 Capstone: Telegram, Sheets & Gmail

**Faculty reference:** *Day 9 · Capstone: your team meets the real world*.
This is the student-specific Loomora adaptation of Sweet Crumbs' example, using **Gemini** instead of Groq and the exact Day 08 boutique catalogue/owner-approval workflow.

## What was preserved from Day 08
- `tools.py`, `agents.py`, `team.py` and the training `app.py`, plus the existing Day 08 25-test regression suite.
- Three specialists: Sales & Support, Marketing (drafts only), Operations (after owner approval only), and the Supervisor.
- Local INR pricing route and known-product Marketing caption route avoid unnecessary Gemini API calls.
- Pydantic strict validated fictional draft + Python total check; `InMemorySaver` interrupt/resume; no real business transactions.

## What was added in Day 09
- `bot.py`: Telegram polling, `/start`, `/myid`, private customer and owner chats; approval buttons verified by Telegram owner ID.
- `bot_security.py`: independent checks for owner identity, role spoofing and callback data.
- `adapters.py`: local CSV first; optional Google Sheets mirror, optional owner-only Gmail notification (BOTH OFF by default).
- Tests, workflow diagram, .env.example and complete Windows VS Code guide.

## Start here
See **VS_CODE_SETUP.md**. Python 3.12. In the inner Day-09 folder:
```bat
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
set PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe run_day09_offline_demo.py
copy .env.example .env
notepad .env
.\.venv\Scripts\python.exe bot.py
```

## Important limits
- **Not deployed**: no BotFather token or integrations configured by the package author; Telegram/Sheets/Gmail live flow needs student testing.
- **No real transactions**: fictional demo drafts only, not confirmations or payments.
- **Security**: an `Owner:` string alone cannot grant Telegram owner access; only matching Telegram user ID can. `.env`, service-account JSON, logs and local customer CSVs are excluded by `.gitignore`.
- **Durability**: pending buttons and graph checkpoints are RAM-only; restarting invalidates them. No production-grade concurrency or distributed transaction guarantees.
- **External writes**: both `ENABLE_GOOGLE_SHEETS=0` and `ENABLE_GMAIL=0` by default; turning them on sends actual information to the configured destinations. Test only with fictional data.

## Completion evidence
Day 08's 25 automated and 6 fixture tests were observed to pass earlier. Day 09 live Telegram/Sheets/Gmail execution has not been verified and must **not** be reported as passed until tested.


## Day 09 completion evidence — 3 December 2026

The user executed the project in VS Code and observed **42/42 pytest tests passing** and **9/9 offline adapter tests passing**. Their Telegram bot started and replied to `/myid`, their owner Marketing route returned an offline template caption, their Google Sheets service account successfully read the configured sheet, and Gmail SMTP login succeeded. The user additionally reported successful owner-approval buttons, a new approved fictional row in Google Sheets, and arrival of the Gmail notification.

Read `EXPERIMENT_RESULTS.md` for the provenance and limitations of these checks. `day09_offline_results_screenshot_transcription.csv` reproduces the nine visible PASS lines from the test-output screenshot; the locally generated original CSV was not supplied here.

**Secrets not included:** `.env`, `credentials.json`, Telegram tokens, App Passwords, and approved customer-draft records. The earlier Telegram bot token was exposed in a screenshot and should be rotated using BotFather `/revoke`.
