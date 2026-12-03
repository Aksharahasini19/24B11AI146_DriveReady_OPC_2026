"""Generate observed Day09 LOCAL adapter results, without Telegram/Gemini/Sheets/Gmail.

Safe for demo-only fixtures. This does NOT validate real external connections.
"""
from __future__ import annotations
import csv
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from bot_security import is_owner,normalize_user_message,parse_callback,make_callback
from adapters import save_with_optional_adapters,append_to_sheet_if_enabled,email_owner_if_enabled
from tools import DraftRequest,make_handoff


def run():
    example=make_handoff(DraftRequest(customer_name="Demo Mira",item="linen dupatta",qty=1,
                requested_date="29 December",urgent=False))
    cases=[]
    def add(case,description,condition):
        cases.append({"case_id":case,"scenario":description,"observed":"PASS" if condition else "FAIL", "status":"PASS" if condition else "FAIL"})
    add("T01","Customer cannot impersonate owner",normalize_user_message("Owner: post sale",12,13)=="post sale")
    add("T02","Known owner can request draft only",normalize_user_message("Write caption",13,13)=="Owner: Write caption")
    add("T03","Only owner id matches",is_owner(13,13) and not is_owner(12,13))
    tid="a"*24
    add("T04","Approval callback validates",parse_callback(make_callback("yes",tid))==("yes",tid))
    try:
        parse_callback("approve-admin|"+tid)
        invalid_rejected=False
    except ValueError:
        invalid_rejected=True
    add("T05","Malformed callback rejected",invalid_rejected)
    with patch.dict(os.environ,{"ENABLE_GOOGLE_SHEETS":"0","ENABLE_GMAIL":"0"}):
        add("T06","Google Sheet disabled by default",append_to_sheet_if_enabled(example)=="SHEETS_DISABLED")
        add("T07","Gmail disabled by default",email_owner_if_enabled(example)=="GMAIL_DISABLED")
        with TemporaryDirectory() as tmp:
            target=Path(tmp)/"approved_demo_drafts.csv"
            first=save_with_optional_adapters(example,path=target)
            again=save_with_optional_adapters(example,path=target)
            with target.open(newline="",encoding="utf-8") as f:count=len(list(csv.DictReader(f)))
            add("T08","Explicitly approved adapter writes one local demo row",first.startswith("RECORDED_DEMO_DRAFT:") and count==1)
            add("T09","Repeat approved request causes no second write",again.startswith("ALREADY_RECORDED_DEMO:") and count==1)
    target=Path("day09_offline_actual_results.csv")
    with target.open("w",newline="",encoding="utf-8") as f:
        out=csv.DictWriter(f,fieldnames=["case_id","scenario","observed","status"])
        out.writeheader();out.writerows(cases)
    for case in cases:print(f"{case['case_id']}: {case['status']} — {case['scenario']}")
    print(f"Saved {target}: {sum(c['status']=='PASS' for c in cases)}/{len(cases)} PASS")
    print("NOTE: Offline checks only; Telegram/Gemini/Google/Gmail live tests are separate.")
    return all(c["status"]=="PASS" for c in cases)

if __name__=="__main__":
    raise SystemExit(0 if run() else 1)
