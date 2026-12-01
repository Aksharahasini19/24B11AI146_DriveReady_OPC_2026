# Day 03 — Loomora AI: First Agent with LangChain

A Google Gemini adaptation of the faculty Day 3 exercises, following the four-file layout of the referenced Medivora Day-03 folder. **All boutique information and prices are fictional learning examples.**

## Files
- `Loomora_AI_Day_03.ipynb` — Google Colab notebook with runnable sections.
- `task.py` — Python implementation of LangChain chat, memory, testing and agent preview.
- `tests.csv` — 10 Loomora customer questions with `question,must_include` columns.
- `README.md` — setup, experiments and limitations.

## Run in Google Colab
1. Upload/open `Loomora_AI_Day_03.ipynb` in Colab.
2. In **Secrets** (key icon), add `GEMINI_API_KEY` and grant notebook access. Never paste the key into GitHub.
3. Run cells in order. The notebook creates `tests.csv` automatically; no manual CSV upload is needed.
4. The notebook evaluates 10 cases across four runs: baseline temperature 0.3, improved temperature 0.3, and improved temperature 1.0 twice.
5. Optional interactive cell: enter `exit` to finish.

Local run: `pip install langchain langchain-google-genai` then set `GEMINI_API_KEY` and run `python Day-03/task.py` from the repository root. Change `GEMINI_MODEL` if your key does not support the default `gemini-2.5-flash`.

## Faculty assignment mapping
- `ChatPromptTemplate`, `MessagesPlaceholder`, `ChatGoogleGenerativeAI`, `StrOutputParser` form an LCEL chain.
- Memory stores up to four recent user/assistant pairs in the current session.
- Ten boutique FAQs are tested using the faculty-style case-insensitive `must_include` substring rubric.
- Compare baseline vs improved prompt; repeat temperature 1.0 to observe variation.
- `create_agent(..., tools=[])` demonstrates the first agent shell, **without tool use**.
- Two typed Day 4 preparation functions: `get_price` and `is_available` (catalogue membership only).

## Plain code vs LLM vs agent
| Job | Appropriate approach |
| --- | --- |
| Multiply fictional garment price by quantity | Plain Python code |
| Write a friendly description of a clothing collection | One LLM call |
| Check authorized stock, compare tailoring slots, then draft a reservation for approval | Future tool-using agent |

## Important limitations
- There is **no live stock, ordering, payments, delivery or tailoring booking integration**.
- Substring matches do not prove safety or factual correctness. Review generated answers manually.
- API errors are reported rather than treated as successful tests.
- `day03_actual_results.csv` is generated after running evaluation; no results or pass rates are claimed in advance.
- Code syntax and notebook structure were validated; live Gemini execution requires your API key.
