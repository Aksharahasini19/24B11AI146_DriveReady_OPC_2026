# Day 01 — How LLMs work and your first API call

**Faculty materials:** `agenticAI_Day1.ipynb` and `Day 1 · How LLMs work and your first API call.html`. The faculty's Sweet Crumbs bakery is used as a learning model, not a code source or business identity.

## Day 1 learning goals
Understand next-token prediction, tokens, temperature, stateless API calls, context-window limits, hallucinations and direct API access. Use a Groq-hosted model for one first business question. The faculty notebook uses LangChain `ChatGroq`, and the HTML teaches the OpenAI-compatible SDK. Both styles appear in this original Loomora notebook.

## Loomora scenario (fictional teaching facts)
1. Custom stitching is accepted **as an illustrative policy**, not an actual deployed service.
2. Custom orders require at least 72 hours' notice in this example.
3. The example boutique works with cotton, linen and silk.
4. Basic blouse stitching **starts** at ₹499 in the example, not a binding quote.
5. Alterations require garment inspection before acceptance.

Three non-negotiable rules: **never invent** stock or prices, **never promise** delivery or automatic order confirmation, and **escalate unknowns** to the owner without implying that someone was contacted. The assistant is not a live store chatbot; it answers from supplied example facts.

## Google Colab: no local installation required
1. Open [Loomora_AI_Day_01.ipynb](Loomora_AI_Day_01.ipynb) in Colab via GitHub (once committed) or upload the notebook to Colab.
2. Create your key at https://console.groq.com/keys. Save `GROQ_API_KEY` in Colab **Secrets** and enable notebook access.
3. Run cells top to bottom. The notebook installs `openai` and `langchain-groq` and retrieves the secret without printing it.
4. If the default `openai/gpt-oss-20b` model is unavailable, check model availability in Groq and set `GROQ_MODEL` for your notebook session.
5. Record your **actual** responses in `EXPERIMENT_RESULTS.md` and `test_results.csv`. No live API experiments have been run in the preparation environment.

## Faculty's practical tasks mapped to Loomora
- First API call: ask whether a custom blouse can be ready tomorrow.
- Five facts / three rules / three real questions: visible in `task.py`.
- Temperature: generate three tagline suggestions at 0.2 and three at 1.2.
- Hallucination: question about delivery to Kakinada, first grounded then without the facts; **do not treat ungrounded model output as truth**.
- No memory: send independent calls with a customer name, then explicitly include history.
- Tokens: compare `response.usage.prompt_tokens` for an English and Telugu question, using the same system instructions.
- Prompt Guard: faculty notebook demonstrates it; included as optional illustration, not a security boundary. Availability can vary.

## Ten customer questions for Day 2
1. What types of fabrics can you work with?
2. Do you offer custom blouse stitching?
3. How much does basic blouse stitching cost?
4. Can my order be ready tomorrow?
5. Can I bring my own fabric?
6. Are bridal blouses available?
7. How do I share measurements securely?
8. Do you deliver to Kakinada?
9. Do you offer alterations?
10. Is silk in stock today?

Questions 5–8 and 10 do not have verified answers in the sample policies; the assistant should say that the owner needs to confirm.

## Tests
Run `python -m unittest discover -s tests -v` from repository root; these tests check code/prompt structure **offline** and do not make any Groq calls.

## Status
Source and notebook prepared; offline tests passed; live API behavior, actual token counts, optional guard model and model availability have **not** been validated. Do not report invented accuracy or screenshots.
