"""Offline receipt reconciliation and same-page prompt comparison."""

import json
from collections import Counter
from PIL import Image
from benchmarks.scripts.table_sft import (
    ROOT,
    MODEL,
    BASE,
    assess,
    score,
    compact,
    digest,
    read_lines,
)
from benchmarks.scripts.table_sft_live import RUN, EVIDENCE, require
from benchmarks.scripts.table_sft_examples import OUT, LIMIT, schedule, audit


def replay():
    controls = audit()
    require(
        controls == json.loads((EVIDENCE / "validation-audit.json").read_text()),
        "control drift",
    )
    plan = schedule()
    require(
        plan
        == json.loads((OUT / "plan.json").read_text())
        == json.loads((EVIDENCE / "examples-plan.json").read_text()),
        "plan drift",
    )
    trials = read_lines(OUT / "candidate.jsonl")
    gold = read_lines(ROOT / "validation/gold.jsonl")
    evidence = []
    for row, p in zip(plan, trials, strict=True):
        path = ROOT / row["image"]
        folder = OUT / path.stem
        raw = (folder / "native.json").read_bytes()
        data = json.loads(raw)
        usage = data["usageMetadata"]
        before = json.loads((folder / "count.json").read_text())["totalTokens"]
        billed = usage["promptTokenCount"]
        cost = (
            billed * 300
            - usage.get("cachedContentTokenCount", 0) * 270
            + 2500
            * (usage["candidatesTokenCount"] + usage.get("thoughtsTokenCount", 0))
        )
        (candidate,) = data["candidates"]
        answer = json.loads(
            "".join(
                v["text"] for v in candidate["content"]["parts"] if not v.get("thought")
            )
        )
        require(
            digest(raw) == p["native_sha256"]
            and p["sha256"] == row["sha256"]
            and data["modelVersion"] == p["model"] == BASE
            and candidate["finishReason"] == "STOP"
            and answer == p["prediction"]
            and cost == p["nano_usd"]
            and p["usd"] == cost / 1e9
            and before == billed == p["counted_input"] == p["billed_input"]
            and json.loads((folder / "reserved.json").read_text())["body"]
            == row["body"]
            and json.loads((folder / "timing.json").read_text())["seconds"]
            == p["seconds"],
            "reconciliation",
        )
        target = gold[int(path.stem) - 101]
        with Image.open(path) as image:
            checks = assess(target, answer, image.size)

        def holds(doc):
            return {
                (i, h["row"], h["cell"])
                for i, t in enumerate(doc["tables"])
                for h in t["uncertain_cells"]
            }

        actual, expected = holds(answer), holds(target)
        evidence.append(
            dict(
                page=path.stem,
                checks=checks,
                correct_hold_cells=len(actual & expected),
                extra_hold_cells=len(actual - expected),
                missed_hold_cells=len(expected - actual),
                count=billed,
                seconds=p["seconds"],
                nano_usd=cost,
                native_sha256=digest(raw),
            )
        )
    require(sum(r["nano_usd"] for r in evidence) <= LIMIT, "budget exceeded")
    pairs = OUT / "comparison.jsonl"
    pairs.write_text(
        "".join(
            compact(p) + "\n"
            for p in trials
            + [p for p in read_lines(RUN / "pairs.jsonl") if p["model"] == MODEL]
        )
    )
    report = score(ROOT, "validation", pairs, None)
    for name, rows in [
        ("original", [r for r in controls if r["model"] == BASE]),
        ("examples", evidence),
        ("Sol", [r for r in controls if r["model"] == MODEL]),
    ]:
        print(
            name,
            Counter(k for r in rows for k, v in r["checks"].items() if v),
            [
                sum(r[k] for r in rows)
                for k in ("correct_hold_cells", "extra_hold_cells", "missed_hold_cells")
            ],
            sum(all(v for k, v in r["checks"].items() if k != "bbox") for r in rows),
        )
    print({k: v for k, v in report["arms"][BASE].items() if k != "failures"})
    (EVIDENCE / "examples-result.json").write_text(
        json.dumps(dict(report=report, audit=evidence), indent=2) + "\n"
    )


if __name__ == "__main__":
    replay()
