# Day 08 — exact Windows VS Code instructions

You already finished Day 07 with Python 3.12 and VS Code. Do **not** modify or overwrite your Day-07 project.

1. Download `Loomora_AI_Day08_VSCode_Ready.zip`, right-click → **Extract All**.
2. VS Code → **File → Open Folder** → open the **inner `Day-08`** folder.
3. Terminal → New Terminal. Your prompt should end with `Day-08>`.
4. In Command Prompt (CMD), create your local environment:
   ```cmd
   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe -m pip check
   ```
5. Make a private Gemini key file. **The key shown in your earlier screenshot was exposed; revoke it first and use a new one.**
   ```cmd
   copy .env.example .env
   notepad .env
   ```
   Replace `PASTE_YOUR_NEW_KEY_HERE` without showing it in screenshots or GitHub.
6. Your earlier Windows setup had a LangSmith pytest auto-plugin blocked by Application Control. If the same thing happens again, use **CMD**, not PowerShell:
   ```cmd
   set PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
   .\.venv\Scripts\python.exe -m pytest -q
   ```
7. Run the Gemini-free six-case graph test and record the real result:
   ```cmd
   .\.venv\Scripts\python.exe run_offline_demo.py
   ```
   It should generate `day08_offline_actual_results.csv`. Do not count them as live Gemini tests.
8. Show the faculty recursion-limit safety experiment (no Gemini or writes):
   ```cmd
   .\.venv\Scripts\python.exe run_loop_safety_demo.py
   ```
   Expect a caught `GraphRecursionError`. It deliberately loops only in a separate, harmless demonstration; the real approval graph remains safe.
9. Start the agent team:
   ```cmd
   .\.venv\Scripts\python.exe app.py
   ```
10. Try these **fictional** messages separately:
   - `What is the demo price of a cotton kurti?` → Sales answers; no owner gate
   - `Demo Ravi wants 1 silk scarf on 26 December, not urgent.` → Sales → owner prompt; choose **no**; nothing saved
   - `Demo Asha wants 2 cotton kurtis on 24 December, not urgent.` → Sales → owner prompt; choose **yes** after verifying the fields; record should be in `data/approved_demo_drafts.csv`, and an invoice *preview* displayed
   - `Owner: write a festive social post about cotton kurtis.` → Marketing draft only, not posted
   - `What are your exact shipping areas?` → Sales says this detail isn't confirmed; never fabricate
11. `quit` exits. Inspect `team.log` for supervisor decisions, and inspect local CSV after owner approval. Never upload `.env`, `.venv`, `team.log`, or `data/*.csv` with customer content.
12. Screenshot test outputs without the `.env` tab showing. Upload **only** your generated `day08_offline_actual_results.csv` here, and the executed source files can then be documented for GitHub.

**Optional Chroma vector search:** `pip install -r requirements-rag.txt` and `USE_CHROMA=1` in `.env`; the first run downloads a local embedding model, and the vectors live in `data/chroma/` (ignored by Git).
