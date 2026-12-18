"""Offline Scout 131 charge and evidence checks. Never issues inference."""

import sys
from benchmarks.scripts.scout131 import g, m
from benchmarks.scripts import scout119_crop_audit


def audit():
    wallet = g.load(g.E / "ledger.json")
    paid = held = 0
    by_lane = dict.fromkeys(g.CAPS, 0)
    for row in wallet["calls"]:
        key = row["attempt"]
        assert not row["in_flight"]
        slot = key.removesuffix("-recovery")
        record, body, raw = g.body_for(slot)
        assert row["sha256"] == g.digest(raw)
        if key == "barney-xhigh":
            response = (g.ROOT / row["response"]).read_bytes()
            assert g.digest(response) == row["response_sha256"]
            data = g.load_bytes(response)
            (c,) = data["candidates"]
            assert c["content"]["parts"] == [{"text": ""}]
            assert data["modelVersion"] == g.NEON and c["finishReason"] == "MAX_TOKENS"
            usage = data["usageMetadata"]
            assert (
                usage["totalTokenCount"]
                == usage["promptTokenCount"] + usage["thoughtsTokenCount"]
            )
            assert (
                usage["thoughtsTokenCount"] == 32768
                and usage.get("candidatesTokenCount", 0) == 0
            )
            assert usage.get("cachedContentTokenCount", 0) == 0
            cost = usage["promptTokenCount"] * 1500 + usage["thoughtsTokenCount"] * 7500
            assert cost == 248847000 <= row["reserve_nanousd"]
            row.update(
                original_confidence="invalid-accounting",
                confidence="output-budget-exhausted",
                visible_tokens_by_subtraction=0,
                cost_nanousd=cost,
            )
            paid += cost
            by_lane["ocr"] += cost
            continue
        if row["cost_nanousd"] is None:
            held += row["reserve_nanousd"]
            by_lane[row["lane"]] += row["reserve_nanousd"]
            continue
        response = (g.ROOT / row["response"]).read_bytes()
        assert g.digest(response) == row["response_sha256"]
        data = g.load_bytes(response)
        model = record["model"]
        cost = g.rated_cost(model, body, data)
        assert row["cost_nanousd"] == cost <= row["reserve_nanousd"]
        paid += cost
        by_lane[row["lane"]] += cost
        if row["confidence"] != "eligible":
            continue
        text = g.parse(model, body, data)
        assert text == (g.RAW / (key + ".answer.txt")).read_text()
        if record["lane"] != "crop":
            suffix = ".diagnostic.json" if record["lane"] == "table" else ".score.json"
            assert m.semantic_score(record, text) == g.load(g.E / (key + suffix))
    assert all(v <= g.CAPS[k] for k, v in by_lane.items())
    assert paid + held <= 9000000000
    print("Paid, held (nanodollars)", paid, held)
    if "close" in sys.argv:
        wallet["closed"] = True
        g.save(g.E / "ledger.json", wallet)
        paths = [p for p in g.RAW.glob("*") if p.suffix in {".json", ".txt"}]
        paths += list((g.ROOT / "benchmarks/scripts").glob("scout131*.py"))
        paths += [g.ROOT / "tools/helium131_runtime.py"]
        paths += list(
            (g.ROOT / "output/runs").glob(
                "helium131*/02_crop_illustrations_guided_v1/illustration_manifest.jsonl"
            )
        )
        g.save(
            g.E / "manifest.json",
            {
                str(p.relative_to(g.ROOT)): dict(
                    bytes=p.stat().st_size, sha256=g.digest(p.read_bytes())
                )
                for p in sorted(paths)
            },
        )


if __name__ == "__main__":
    if len(sys.argv) > 2:
        scout119_crop_audit.E = g.E
        scout119_crop_audit.main()
    else:
        audit()
