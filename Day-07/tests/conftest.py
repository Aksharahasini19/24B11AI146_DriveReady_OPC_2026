"""Test the real LangGraph with deterministic extraction; no Gemini quota needed."""
import pytest
from tools import DraftRequest


class FakeExtractor:
    def invoke(self, message):
        message = message.casefold()
        if "donut" in message or "unknown" in message:
            return {"customer_name": "Demo Asha", "item": "donut", "qty": 3,
                    "requested_date": "Friday", "urgent": False, "notes": ""}
        if "missing date" in message:
            return {"customer_name": "Demo Asha", "item": "cotton kurti", "qty": 2,
                    "requested_date": "", "urgent": False, "notes": ""}
        return DraftRequest(customer_name="Demo Asha", item="cotton kurti", qty=2,
                            requested_date="24 December", urgent=False, notes="Sample only")


@pytest.fixture
def fake_extractor():
    return FakeExtractor()
