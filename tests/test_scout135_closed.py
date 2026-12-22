"""Validate the public Attempt 110 records without a provider or raw payloads."""

import json
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parents[1] / "docs/evals/evidence/110-claude56"


def load(name):
    return json.loads((EVIDENCE / name).read_text())


def test_closed_native_receipts_reconcile():
    a = load("anthropic.json")
    b = load("ledger.json")
    assert a["closed"] and b["closed"]
    assert len(a["calls"]) == 8 and len(b["calls"]) == 4
    nano = 0
    for name, row in a["calls"].items():
        model = name.split("-")[0]
        assert row["served"] == f"claude-{model}-5-6"
        rate = {"opus": 4, "sonnet": 2}[model]
        usage = row["usage"]
        assert row["count"] == usage["input_tokens"]
        assert row["cost"] == rate * (row["count"] + 5 * usage["output_tokens"])
        assert row["cost"] <= row["reserve"]
        nano += 1000 * row["cost"]
    for row in b["calls"]:
        assert not row["in_flight"]
        assert row["cost_nanousd"] <= row["reserve_nanousd"]
        nano += row["cost_nanousd"]
    assert nano == load("audit.json")["nanousd"] == 411946250


def test_no_promotion_from_diagnostics():
    for model in ("opus", "sonnet"):
        for level in ("", "-xhigh"):
            score = load(f"{model}-barney{level}.score.json")
            assert score["ratio"] < 0.99 and not score["gate"]
        assert load(f"{model}-image-positive.count.json")["status"] == 400
        assert (
            load(f"{model}-runtime-12-candidate-detector-4-mime.count.json")["status"]
            == 400
        )
    for proposal in load("audit.json")["proposals_only"].values():
        assert sum(proposal["loss"].values()) > 0
