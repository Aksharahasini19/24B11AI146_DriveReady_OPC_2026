"""Run the Loomora Day 07 VS Code terminal demonstration: python app.py."""
from __future__ import annotations

import uuid
from langgraph.types import Command
from graph import build_graph
from tools import make_model_extractor


def main() -> None:
    print("Loomora AI — Day 07: Owner-gated, fictional boutique requests")
    print("Nothing is a real order; only demo requests approved by the OWNER are logged.")
    print("Enter 'quit' to exit. Include demo name, item, quantity and requested date.")
    try:
        extractor = make_model_extractor()
    except Exception as exc:
        print("Configuration error:", str(exc)[:220])
        return
    graph = build_graph(extractor)
    while True:
        try:
            message = input("\nCustomer demo request (or 'quit'): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break
        if message.casefold() == "quit":
            break
        if not message:
            continue
        config = {"configurable": {"thread_id": f"loomora07-{uuid.uuid4().hex}"}}
        try:
            result = graph.invoke({"message": message}, config=config)
            if "__interrupt__" in result:
                payload = result["__interrupt__"][0].value
                draft = payload["draft"]
                print("\nOWNER APPROVAL REQUIRED (fictional draft only)")
                print(f"  Customer: {draft['customer_name']}")
                print(f"  Item:     {draft['qty']} x {draft['item']}")
                print(f"  Date:     {draft['requested_date']} (requested, not confirmed)")
                print(f"  Urgent:   {draft['urgent']}")
                print(f"  Notes:    {draft['notes'] or '(none)'}")
                print(f"  Demo INR: {draft['demo_total_inr']}")
                choice = input("OWNER ONLY — type 'yes' to record this demo draft; otherwise 'no': ")
                result = graph.invoke(Command(resume=choice), config=config)
            print("\nLoomora:", result.get("reply", "No final answer returned."))
            if result.get("receipt"):
                print("Audit:", result["receipt"])
        except Exception as exc:
            print("\nCould not prepare or complete this demo request.")
            print("Include a fictional customer name, listed item, positive quantity and requested date.")
            print("Technical detail:", type(exc).__name__, "(redact credentials when sharing logs)")
            print("An API error does not prove a write succeeded; inspect the local CSV before retrying.")


if __name__ == "__main__":
    main()
