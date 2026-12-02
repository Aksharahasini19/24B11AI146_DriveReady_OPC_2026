# Run Loomora AI Day 07 in VS Code — Windows walkthrough

This Day 07 faculty session moves from **Google Colab** to **local VS Code**. You can keep Day 01–06 on GitHub and do not need to restart their notebooks.

## 1 · Extract and open the folder

- Download `Loomora_AI_Day07_VSCode_Ready.zip` from ChatGPT.
- Right-click the ZIP in Windows Explorer → **Extract All**. A folder such as `Loomora_AI_Day07/Day-07` will appear.
- Open VS Code → **File → Open Folder** → select the inner **Day-07** folder containing `app.py`, `tools.py`, `graph.py`.

## 2 · Set up an isolated Python environment

Select **Terminal → New Terminal** and paste these commands **one at a time** in the VS Code PowerShell terminal:

```powershell
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If `py` is not recognized, try `python --version` and `python -m venv .venv`. If Python is not installed, download it from python.org; check **Add python.exe to PATH** during installation.

The direct `.venv\Scripts\python.exe` calls work even if PowerShell blocks `Activate.ps1`.

## 3 · Create your private Gemini key file

```powershell
Copy-Item .env.example .env
notepad .env
```

Replace `replace_with_your_own_gemini_api_key` with your **existing** Gemini API key, save the file, and close Notepad. The file stays local; do **not** send `.env` in ChatGPT or GitHub. The project uses `gemini-3.1-flash-lite` unless your own account needs a supported alternative through `GEMINI_MODEL`.

## 4 · Test the approval rules without API charges

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe run_offline_demo.py
```

- `pytest` verifies approval yes/no, invalid items, owner answers other than yes, duplicate protection, and thread separation.
- `run_offline_demo.py` produces `day07_offline_actual_results.csv` with **actual local-run** outcomes; it uses a deterministic fake extractor instead of Gemini, so it cannot assess LLM accuracy.
- If tests fail, copy their **error traceback without API keys** into ChatGPT.

## 5 · Start the live Day 07 Gemini project

```powershell
.\.venv\Scripts\python.exe app.py
```

Sample input (fictional only):

```text
Demo Asha wants 2 cotton kurtis on 24 December, not urgent.
```

The output should show a draft like `Demo Asha · 2 x cotton kurti · 24 December · INR 1598`, followed by **OWNER ONLY — yes/no**. Type **no** first. Look under `data/`: there should be no new CSV row. Then send a different fully fictional request, type **yes**, and inspect `data/approved_demo_drafts.csv`. If Gemini returns 503, do not assume it saved the request; check the CSV for actual evidence.

## 6 · Upload Day 07 after running

When you have finished, share **`day07_offline_actual_results.csv`** and (if applicable) the pytest test report. ChatGPT can review them and commit verified Day 07 code and results to `Aksharahasini19/24B11AI146_DriveReady_OPC_2026/Day-07`.

Do not publish `.env`, your virtual environment, private conversations, or any CSV containing actual people. `data/*.csv` is excluded in `.gitignore`; the independent offline test CSV has only synthetic fixture labels.

## What if a live Gemini extraction fails?

Use the error text *without your key*. Re-run only a **new fictional request** after the API recovers. The graph doesn't save anything until an owner-approved operation runs. A local CSV file is not a real order or payment confirmation.
