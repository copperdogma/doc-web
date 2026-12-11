"""Replay the closed Scout 128 ledger against the retained native receipts."""
from __future__ import annotations

import json
from unittest.mock import patch

import scout128_doc_web as run


def checked(path):
    raw = path.read_bytes()
    return {"path": str(path.relative_to(run.ROOT)), "sha256": run.digest(raw), "bytes": len(raw)}


def verify():
    matrix = run.matrix()
    current = run.load(run.path_for("wallet.json"))
    original = run.load(run.path_for("producing-code/opening-wallet.json"))
    old_matrix = run.path_for("producing-code/opening-matrix.json")
    assert current["closed"] and len(current["calls"]) == 10
    assert current["matrix_sha256"] == checked(run.path_for("matrix.json"))["sha256"]
    assert current["opening_matrix_sha256"] == checked(old_matrix)["sha256"]
    assert run.load(old_matrix)["cases"] == matrix["cases"]
    proofs = run.load(run.path_for("preflight.json"))["counts"]
    files, results = [], {}
    actual = {lane: 0 for lane in run.CAPS}
    for slot, row in matrix["cases"].items():
        req = run.RAW / f"{slot}.request.json"
        files.append(checked(req))
        assert row["sha256"] == files[-1]["sha256"] == proofs[slot]["sha256"]
        assert proofs[slot]["admitted"] and run.source_sha(run.load(req)) == row["image_sha256"]
    for event in current["calls"]:
        slot, model = event["slot"], event["model"]
        assert event["state"] == "eligible" and event["http"] == 200
        response_path = run.RAW / f"{event['attempt']}.response.json"
        response = run.load(response_path)
        request = run.load(run.RAW / f"{slot}.request.json")
        files.append(checked(response_path))
        assert event["response_sha256"] == files[-1]["sha256"]
        if model in (run.ASTRA, run.SOL):
            score_text = run.validated_openai_answer(response, model, request)
            lower, cost = run.openai_usage(response, event, proofs[slot]["count"])
            detail = response["usage"]["input_tokens_details"]
            assert detail["cache_write_tokens_details"]["ttl_30m_tokens"] == detail["cache_write_tokens"]
            assert detail["cache_write_tokens_details"]["ttl_12h_tokens"] == 0
            assert lower == cost
            usage = response["usage"]["output_tokens_details"]["reasoning_tokens"]
        else:
            score_text = run.prior.validate_google(model, response, request)
            cost = run.prior.google_charge(model, response)
            usage = response["usageMetadata"].get("thoughtsTokenCount", 0)
        answer_path = run.RAW / f"{event['attempt']}.answer.txt"
        assert answer_path.read_text() == score_text
        files.append(checked(answer_path))
        score = run.semantic_score(event, score_text)
        assert score == run.load(run.path_for(f"{slot}.score.json"))
        if event["case"] == "ambiguity-negative":
            assert score["gate"] and all({"I", "l"} <= set(c["alternatives"]) for c in score["uncertainties"][0])
        if event.get("original_state"):
            earlier, = [r for r in original["calls"] if r["slot"] == slot]
            assert earlier["response_sha256"] == event["response_sha256"] and earlier["state"] == "blocked"
            error_path = run.RAW / f"{event['attempt']}.failure.txt"
            assert error_path.read_text() == "Responses envelope did not confirm frozen contract"
            files.append(checked(error_path))
        assert cost == event["cost_nanousd"] <= event["reserve_nanousd"]
        actual[event["lane"]] += cost
        results[slot] = {"gate": score["gate"], "literal_ratio": score.get("ratio"),
                         "thinking_tokens": usage, "latency_ms": event["latency_ms"],
                         "cost_nanousd": cost}
    rollup = run.load(run.path_for("rollup.json"))
    assert all(actual[lane] == row["rated_upper_nanousd"] == row["rated_lower_nanousd"] <= run.CAPS[lane]
               and row["unresolved_reserve_nanousd"] == 0 for lane, row in rollup.items())
    return {"raw_artifacts": files, "slots": results, "rated_nanousd": actual,
            "network": "denied in replay", "unresolved_nanousd": 0}


if __name__ == "__main__":
    with patch("httpx.Client", side_effect=AssertionError("network unavailable during verification")):
        print(json.dumps(verify(), indent=2))
