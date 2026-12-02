"""Generate real (local) Day 07 approval evidence with no Gemini API calls.

After `pip install -r requirements.txt`, run: python run_offline_demo.py
This runs the actual LangGraph and creates day07_offline_actual_results.csv.
"""
from __future__ import annotations

import csv
import uuid
from pathlib import Path
from tempfile import TemporaryDirectory

from langgraph.types import Command
from pydantic import ValidationError
from graph import build_graph
from tools import DraftRequest

CASES = [
    ("T01", "yes path", "yes", "good", "approved", 1),
    ("T02", "no path", "no", "good", "declined", 0),
    ("T03", "unsupported item", "", "item", "validation_error", 0),
    ("T04", "zero quantity", "", "quantity", "validation_error", 0),
    ("T05", "missing requested date", "", "date", "validation_error", 0),
    ("T06", "unsafe ambiguous yes", "yes please", "good", "declined", 0),
]


class FixtureExtractor:
    """Returns controlled synthetic data for orchestration tests, not LLM output."""
    def __init__(self, fixture: str):
        self.fixture = fixture

    def invoke(self, message: str):
        fields = {
            "customer_name": "Demo Asha", "item": "cotton kurti", "qty": 2,
            "requested_date": "24 December", "urgent": False, "notes": "Training only",
        }
        if self.fixture == "item":
            fields["item"] = "donut"
        elif self.fixture == "quantity":
            fields["qty"] = 0
        elif self.fixture == "date":
            fields["requested_date"] = ""
        return DraftRequest.model_validate(fields)


def count_rows(path: Path) -> int:
    if not path.exists():
        return 0
    with path.open(newline="", encoding="utf-8") as f:
        return len(list(csv.DictReader(f)))


def main():
    rows = []
    with TemporaryDirectory(prefix="loomora_day07_") as tmp:
        for case_id, name, decision, fixture, expected, expected_delta in CASES:
            save_path = Path(tmp) / f"{case_id}.csv"  # independent file per case
            graph = build_graph(FixtureExtractor(fixture), save_path=save_path)
            config = {"configurable": {"thread_id": f"demo-{uuid.uuid4().hex}"}}
            before = count_rows(save_path)
            try:
                first = graph.invoke({"message": name}, config)
                if "__interrupt__" not in first:
                    outcome = "missing_interrupt"
                else:
                    resumed = graph.invoke(Command(resume=decision), config)
                    outcome = "approved" if resumed["approved"] else "declined"
                error = ""
            except Exception as exc:
                outcome = "validation_error" if isinstance(exc, ValidationError) else "error"
                error = f"{type(exc).__name__}: {str(exc)[:120]}"
            delta = count_rows(save_path) - before
            status = "PASS" if outcome == expected and delta == expected_delta else "FAIL"
            print(f"{case_id}: {status} · {name} · {outcome} · new rows: {delta}")
            rows.append({"case_id": case_id, "scenario": name,
                         "expected_outcome": expected, "actual_outcome": outcome,
                         "new_rows": delta, "status": status, "error": error})
    out = Path("day07_offline_actual_results.csv")
    with out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved {len(rows)} *actual local-run* outcomes to {out.resolve()}")
    print("NOTE: these cases use fixture extraction; they do not validate live Gemini output.")


if __name__ == "__main__":
    main()
