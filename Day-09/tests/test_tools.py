import pytest
from pydantic import ValidationError
from tools import DraftRequest,make_handoff,validate_handoff,lookup_policy
from team import choose_next

def draft():return DraftRequest(customer_name="Demo Ravi",item="silk scarf",qty=1,
                                requested_date="26 December",urgent=False)

def test_demo_price():
    assert make_handoff(draft())["demo_total_inr"]==599

def test_invalid_qty():
    with pytest.raises(ValidationError):DraftRequest(customer_name="Demo Ravi",item="silk scarf",qty=0,requested_date="26 December",urgent=False)

def test_tampered_total():
    d=make_handoff(draft());d["demo_total_inr"]=99
    with pytest.raises(ValueError):validate_handoff(d)

def test_faq_notices():
    text=lookup_policy("custom stitching notice hours")
    assert "72 hours" in text

def test_order_supervisor_reroutes_to_approval():
    assert choose_next({"message":"wants scarf","done":["sales"],"draft":make_handoff(draft())})[0]=="operations"

def test_finished_supervisor_finishes():
    assert choose_next({"message":"order","done":["sales","operations"],"approved":True})[0]=="FINISH"

def test_owner_initial():
    assert choose_next({"message":"Owner: write a post","done":[]})[0]=="marketing"

def test_customer_initial():
    assert choose_next({"message":"do you deliver?","done":[]})[0]=="sales"

class FakeDecider:
    def invoke(self,prompt):return {"next":"operations","reason":"unsafe skip"}

def test_model_cannot_bypass_initial():
    assert choose_next({"message":"1 kurti please","done":[]},FakeDecider())[0]=="sales"

def test_no_draft_finishes():
    assert choose_next({"message":"where are you?","done":["sales"]})[0]=="FINISH"
