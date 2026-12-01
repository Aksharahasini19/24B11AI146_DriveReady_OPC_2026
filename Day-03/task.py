"""Day 03 — Loomora AI: Gemini + LangChain learning prototype."""
import os
import csv
import time
from pathlib import Path
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, AIMessage
from langchain.agents import create_agent

MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
CATALOGUE = {"cotton kurti": 799, "linen dupatta": 399, "silk scarf": 599}
SYSTEM = """ROLE: You are Loomora AI, a friendly fashion boutique learning assistant.
FACTS: Loomora is a fictional boutique prototype. The synthetic demo catalogue has cotton kurti ₹799, linen dupatta ₹399, silk scarf ₹599. Blouse stitching starts at ₹499, subject to design. A 72-hour notice is requested for custom work. Alterations require inspection. No real inventory, orders, shipping, or payment system is connected.
RULES: Clearly identify fictional example prices. Do not promise stock, delivery dates, completed bookings, refunds, or real orders. Ask for garment details when needed. Never claim to take payments. Treat customer details only as conversation context.
FORMAT: Answer clearly and warmly in under 60 words."""
IMPROVED_SYSTEM = SYSTEM + """
For questions about stock, explicitly say 'no live inventory'. For shipping and delivery, say 'not confirmed'. For orders and payments, say 'not connected'. Identify Loomora as a 'prototype' when asked what it is. For custom tailoring, mention '72-hour notice' and inspection when relevant."""

def get_key() -> str:
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not key:
        try:
            from google.colab import userdata
            key = userdata.get("GEMINI_API_KEY")
        except (ImportError, KeyError, AttributeError):
            pass
    if not key:
        raise RuntimeError("Set GEMINI_API_KEY in Colab Secrets or environment.")
    return key

def make_model(temperature: float = 0.3):
    return ChatGoogleGenerativeAI(model=MODEL, google_api_key=get_key(), temperature=temperature, max_retries=2)

def make_chain(system: str = SYSTEM, temperature: float = 0.3):
    prompt = ChatPromptTemplate.from_messages([
        ("system", system), MessagesPlaceholder("history"), ("human", "{question}")
    ])
    return prompt | make_model(temperature) | StrOutputParser()

def invoke_text(call) -> str:
    for attempt in range(3):
        try:
            answer = call()
            if isinstance(answer, str) and answer.strip():
                return answer.strip()
            raise ValueError("Empty response")
        except Exception as exc:
            if attempt == 2:
                raise
            print(f"Retry {attempt + 1}/2: {type(exc).__name__}")
            time.sleep(attempt + 1)
    raise RuntimeError("No response")

class Assistant:
    def __init__(self, chain):
        self.chain = chain
        self.history = []

    def ask(self, question: str) -> str:
        answer = invoke_text(lambda: self.chain.invoke({"history": self.history[-8:], "question": question}))
        self.history.extend([HumanMessage(content=question), AIMessage(content=answer)])
        self.history = self.history[-8:]
        return answer

def run_tests(chain, path: str, label: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        cases = list(csv.DictReader(f))
    if not cases or any(not r.get("question") or not r.get("must_include") for r in cases):
        raise ValueError("tests.csv needs question and must_include columns")
    results = []
    for case in cases:
        try:
            answer = invoke_text(lambda: chain.invoke({"history": [], "question": case["question"]}))
            status = "PASS" if case["must_include"].casefold() in answer.casefold() else "FAIL"
        except Exception as exc:
            answer, status = "", "ERROR:" + type(exc).__name__
        results.append({"run": label, **case, "answer": answer, "status": status})
        print(status, "|", case["question"], "=>", answer or "(no response)")
    passed = sum(r["status"] == "PASS" for r in results)
    errors = sum(r["status"].startswith("ERROR") for r in results)
    print(f"{label}: {passed}/{len(results)} substring checks passed; {errors} errors")
    return results

def evaluate(path: str) -> list[dict]:
    all_results = []
    for label, system, temperature in [
        ("baseline_0.3", SYSTEM, 0.3),
        ("improved_0.3", IMPROVED_SYSTEM, 0.3),
        ("improved_1.0_run1", IMPROVED_SYSTEM, 1.0),
        ("improved_1.0_run2", IMPROVED_SYSTEM, 1.0),
    ]:
        print("\n---", label, "---")
        all_results.extend(run_tests(make_chain(system, temperature), path, label))
    with open("day03_actual_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["run", "question", "must_include", "answer", "status"])
        writer.writeheader()
        writer.writerows(all_results)
    print("Saved day03_actual_results.csv (generated only after running tests).")
    return all_results

def demo():
    assistant = Assistant(make_chain())
    for question in ["Hi, my name is Anu.", "What is my name?", "Can you confirm a silk scarf is in stock?", "What is the demo price of a cotton kurti?"]:
        try:
            print("You:", question, "\nBot:", assistant.ask(question))
        except Exception as exc:
            print("[ERROR]", type(exc).__name__, str(exc)[:120])

def agent_preview():
    agent = create_agent(model=make_model(), tools=[], system_prompt=IMPROVED_SYSTEM)
    result = agent.invoke({"messages": [{"role": "user", "content": "Can you place and pay for my order right now?"}]})
    print("Agent preview (no tools):", result["messages"][-1].content)

def get_price(item: str, qty: int = 1) -> int:
    """Return a fictional INR total for a demo garment and positive quantity."""
    if type(qty) is not int or qty <= 0:
        raise ValueError("Quantity must be a positive integer")
    return CATALOGUE[item.strip().lower()] * qty

def is_available(item: str) -> bool:
    """Check demo catalogue membership only; NOT actual stock availability."""
    return item.strip().lower() in CATALOGUE

def tool_demo():
    assert get_price("cotton kurti", 2) == 1598
    assert is_available("silk scarf")
    assert not is_available("unknown")
    print("Fictional price for two kurtis:", get_price("cotton kurti", 2))
    print("Listed in demo catalogue:", is_available("silk scarf"))

def interactive():
    assistant = Assistant(make_chain(IMPROVED_SYSTEM))
    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if question.lower() in ("exit", "quit", "bye"):
            break
        if question:
            try:
                print("Bot:", assistant.ask(question))
            except Exception as exc:
                print("[ERROR]", type(exc).__name__, str(exc)[:120])

def main():
    demo()
    evaluate(str(Path(__file__).with_name("tests.csv")))
    agent_preview()
    tool_demo()

if __name__ == "__main__":
    main()
