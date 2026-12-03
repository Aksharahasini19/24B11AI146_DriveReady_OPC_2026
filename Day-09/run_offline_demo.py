"""Prove six Day 08 supervisor graph cases without Gemini or customer data."""
from __future__ import annotations
import csv,uuid,tempfile
from pathlib import Path
from langgraph.types import Command
from tools import DraftRequest, make_handoff, save_approved_demo_draft
from team import build_graph

def cfg():return {"configurable":{"thread_id":"offline08-"+uuid.uuid4().hex},"recursion_limit":15}

def count_rows(path):
    if not path.exists():return 0
    with path.open(encoding="utf-8",newline="") as f:return len(list(csv.DictReader(f)))

def run():
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/"approved.csv"
        def sales(s):
            update={"reply":"Answered using demo facts.","done":s.get("done",[])+["sales"]}
            if "wants" in s["message"].lower():
                update["draft"]=make_handoff(DraftRequest(customer_name="Demo Ravi",item="silk scarf",
                            qty=1,requested_date="26 December",urgent=False,notes=""))
            return update
        def marketing(s):return {"post":"Review draft: Loomora seasonal styles.",
                                  "reply":"Draft only; not posted.","done":s.get("done",[])+["marketing"]}
        def operations(s):
            if s.get("approved") is not True:raise PermissionError("approval required")
            receipt=save_approved_demo_draft(s["draft"],path=path)
            return {"reply":"Demo recorded (not a real order).","receipt":receipt,
                    "done":s.get("done",[])+["operations"]}
        graph=build_graph({"sales":sales,"marketing":marketing,"operations":operations})
        cases=[]
        def add(id,scenario,expected,passed):
            cases.append({"case_id":id,"scenario":scenario,"expected":expected,
                          "status":"PASS" if passed else "FAIL"})
            print(id,":",cases[-1]["status"],"—",scenario)
        x=graph.invoke({"message":"What is the price?","done":[]},cfg())
        add("T01","Customer FAQ → sales only","sales",x.get("done")==["sales"] and "__interrupt__" not in x)
        x=graph.invoke({"message":"Owner: write a festive post","done":[]},cfg())
        add("T02","Owner marketing → draft only","marketing",x.get("done")==["marketing"] and "__interrupt__" not in x)
        a=cfg();x=graph.invoke({"message":"Demo Ravi wants silk scarf","done":[]},a)
        add("T03","Complete request pauses before write","interrupt",
            "__interrupt__" in x and count_rows(path)==0)
        x=graph.invoke(Command(resume="no"),a)
        add("T04","Owner no → decline; no write","decline",
            x.get("receipt")=="DECLINED_NOT_SAVED" and count_rows(path)==0)
        b=cfg();graph.invoke({"message":"Demo Ravi wants silk scarf","done":[]},b)
        x=graph.invoke(Command(resume="yes"),b)
        add("T05","Owner yes → operations; one row","operations",
            x.get("receipt","").startswith("RECORDED_DEMO_DRAFT:") and count_rows(path)==1)
        c=cfg();graph.invoke({"message":"Demo Ravi wants silk scarf","done":[]},c)
        x=graph.invoke(Command(resume="yes please"),c)
        add("T06","Ambiguous approval declines; no extra row","decline",
            x.get("receipt")=="DECLINED_NOT_SAVED" and count_rows(path)==1)
    out=Path("day08_offline_actual_results.csv")
    with out.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=["case_id","scenario","expected","status"])
        writer.writeheader();writer.writerows(cases)
    print("\nSaved",out,":",sum(r["status"]=="PASS" for r in cases),"/",len(cases),"PASS")
    return 0 if all(r["status"]=="PASS" for r in cases) else 1

if __name__=="__main__":raise SystemExit(run())
