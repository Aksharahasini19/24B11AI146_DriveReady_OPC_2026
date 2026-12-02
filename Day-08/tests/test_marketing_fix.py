"""Day 08 supplemental tests: Gemini content rendering and no-API known caption."""
import pytest
from types import SimpleNamespace
import agents
from team import choose_next


def test_text_content_blocks_hide_provider_extras():
    payload = [{"type":"text", "text":"Lovely Loomora style.",
                "extras":{"signature":"SENSITIVE_PROVIDER_METADATA"}},
               {"type":"reasoning", "text":"do not expose"}]
    assert agents.readable_gemini_text(payload) == "Lovely Loomora style."


def test_text_content_from_model_message():
    msg = SimpleNamespace(content=[{"type":"text","text":"Hello Loomora",
                                   "extras":{"signature":"secret"}}])
    assert agents.readable_gemini_text(msg) == "Hello Loomora"


def test_text_content_string_not_modified():
    assert agents.readable_gemini_text("Hello! ") == "Hello!"


def test_text_content_stringified_blocks_safe():
    blocks = [{"type":"text","text":"Clean marketing copy", "extras":{"signature":"abc"}}]
    assert agents.readable_gemini_text(str(blocks)) == "Clean marketing copy"


def test_local_caption_no_discount_or_false_claim():
    result = agents.local_marketing_caption("Owner: Instagram caption for cotton kurtis and silk scarves; no discounts")
    assert result and "cotton kurtis" in result and "silk scarves" in result
    assert "discount" not in result.casefold() and "in-store" not in result.casefold()


def test_supervisor_does_not_call_gemini_for_owner_post():
    class NoModelCalls:
        def invoke(self, *args, **kwargs):
            raise AssertionError("No model call allowed for deterministic Owner route")
    target, reason = choose_next({"message":"Owner: caption for cotton kurtis", "done":[]}, NoModelCalls())
    assert target == "marketing"


def test_marketing_known_caption_without_gemini(monkeypatch):
    class NoModelCalls:
        def with_structured_output(self, *_): return self
        def invoke(self, *_):
            raise AssertionError("No model call allowed for deterministic caption")
    monkeypatch.setattr(agents,"create_agent",lambda **kwargs: object())
    workers = agents.build_workers(NoModelCalls())
    result = workers["marketing"]({"message":"Owner: Instagram caption for cotton kurtis and silk scarves. No discounts.","done":[]})
    assert result["done"] == ["marketing"]
    assert "OFFLINE TEMPLATE DRAFT" in result["reply"]
    assert "signature" not in result["reply"]
