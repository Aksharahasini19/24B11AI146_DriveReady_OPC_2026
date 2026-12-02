"""Day 08 VS Code terminal app. Start with `python app.py` inside Day-08."""
from __future__ import annotations
import logging,uuid
from pathlib import Path
from langgraph.errors import GraphRecursionError
from langgraph.types import Command
from tools import make_model
from agents import build_workers
from team import build_graph, Decision

def main():
    logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.FileHandler("team.log",encoding="utf-8"),logging.StreamHandler()])
    print("Loomora AI Day 08 | Supervisor + Sales + Marketing + Operations")
    print("Fictional fashion boutique; no real orders, publishing, shipping or payment.")
    print("Owner-only marketing demo: start a message with 'Owner:'.")
    try:
        model=make_model(temperature=0.0)
        decider=model.with_structured_output(Decision)
        graph=build_graph(build_workers(model),decider=decider)
    except Exception as exc:
        print("Setup error:",type(exc).__name__,"— check .env and dependencies; do not share the key")
        return
    while True:
        try:
            msg=input("\nCustomer/Owner demo (or 'quit'): ").strip()
        except (KeyboardInterrupt,EOFError):
            print("\nExiting.");break
        if msg.casefold()=="quit":break
        if not msg:continue
        config={"configurable":{"thread_id":"loomora08-"+uuid.uuid4().hex},"recursion_limit":15}
        try:
            result=graph.invoke({"message":msg,"done":[]},config=config)
            if "__interrupt__" in result:
                payload=result["__interrupt__"][0].value
                draft=payload["draft"]
                print("\nOWNER APPROVAL REQUIRED (fictional draft only)")
                print("Customer:",draft["customer_name"])
                print("Item:",draft["qty"],"x",draft["item"])
                print("Requested date:",draft["requested_date"],"not confirmed")
                print("Demo price: INR",draft["demo_total_inr"])
                print("Urgent:",draft["urgent"],"Notes:",draft["notes"] or "(none)")
                choice=input("OWNER ONLY — enter yes or no: ")
                result=graph.invoke(Command(resume=choice),config=config)
                if "__interrupt__" in result:
                    print("Unexpected repeated approval prompt; NOTHING confirmed.")
                    continue
            print("\nLoomora:",result.get("reply","No reply returned."))
            if result.get("receipt"):
                print("Audit:",result["receipt"])
            print("Completed roles:",", ".join(result.get("done",[])))
        except GraphRecursionError:
            print("Bot: Workflow hit the safety step limit. Owner must review manually.")
        except Exception as exc:
            logging.getLogger("team").warning("request stopped: %s",type(exc).__name__)
            print("Bot: Could not safely complete this demo (",type(exc).__name__,").")
            print("If an API call failed, inspect the local CSV before retrying; do not presume a save.")

if __name__=="__main__":main()
