"""Reconcile saved Scout 134 responses without calling either provider."""

import json
from collections import Counter
from PIL import Image
from benchmarks.scripts.table_sft import (
    read_lines,
    assess,
    score,
    MODEL,
    BASE,
    ROOT,
    digest,
)
from benchmarks.scripts.table_sft_live import RUN, require, EVIDENCE, freeze


def audit():
    plan = freeze()
    require(
        plan
        == json.loads((EVIDENCE / "preflight.json").read_text())
        == json.loads((RUN / "plan.json").read_text()),
        "plan drift",
    )
    labels = read_lines(ROOT / "validation/gold.jsonl")
    entries = read_lines(RUN / "pairs.jsonl")
    out = []
    for index, p in enumerate(entries):
        row = plan["requests"][index // 2]
        is_google = index % 2 == 0
        arm = BASE if is_google else MODEL
        path = ROOT / row["image"]
        folder = RUN / (path.stem + ("-gemini" if is_google else "-sol"))
        raw = (
            folder / ("native.json" if is_google else "openai-source-response-001.json")
        ).read_bytes()
        require(
            p["sha256"] == row["sha256"]
            and p["model"] == arm
            and digest(raw) == p["native_sha256"],
            "receipt identity",
        )
        data = json.loads(raw)
        if is_google:
            count = json.loads((folder / "count.json").read_text())["totalTokens"]
            u = data["usageMetadata"]
            billed = u["promptTokenCount"]
            tokens = u["candidatesTokenCount"] + u.get("thoughtsTokenCount", 0)
            cost = (
                300 * billed - 270 * u.get("cachedContentTokenCount", 0) + 2500 * tokens
            )
            upper = cost
            answer = "".join(
                part["text"]
                for part in data["candidates"][0]["content"]["parts"]
                if not part.get("thought")
            )
            require(
                data["modelVersion"] == arm
                and data["candidates"][0]["finishReason"] == "STOP",
                "Gemini identity",
            )
        else:
            count = json.loads((folder / "ledger.json").read_text())["entries"][0][
                "exact_input_tokens_before_dispatch"
            ]
            u = data["usage"]
            billed = u["input_tokens"]
            detail = u["input_tokens_details"]
            cost = (
                2000 * billed
                - 1900 * detail["cached_tokens"]
                + 500 * detail.get("cache_write_tokens", 0)
                + 10000 * u["output_tokens"]
            )
            upper = (
                cost
                if "cache_write_tokens" in detail
                else cost + 500 * (billed - detail["cached_tokens"])
            )
            answer = next(o for o in data["output"] if o["type"] == "message")[
                "content"
            ][0]["text"]
            require(
                data["model"] == arm and data["status"] == "completed", "Sol identity"
            )
        require(
            count == billed == p["counted_input"] == p["billed_input"]
            and upper == p["nano_usd"]
            and cost / 1e9 == p["usd"]
            and json.loads(answer) == p["prediction"],
            "reconciliation",
        )
        gold = labels[int(path.stem) - 101]
        with Image.open(path) as im:
            checks = assess(gold, p["prediction"], im.size)
            size = im.size

        def positions(page):
            return {
                (cell["row"], cell["cell"])
                for table in page["tables"]
                for cell in table["uncertain_cells"]
            }

        actual = positions(p["prediction"])
        required = positions(gold)
        box = (
            p["prediction"]["tables"][0]["bbox"]
            if p["prediction"]["tables"]
            else [0] * 4
        )
        expected = gold["tables"][0]["bbox"]
        scaled = [x * size[i % 2] / 1000 for i, x in enumerate(box)]
        out.append(
            dict(
                page=path.stem,
                model=arm,
                count=count,
                low_nano_usd=cost,
                high_nano_usd=upper,
                seconds=p["seconds"],
                native_sha256=p["native_sha256"],
                checks=checks,
                expected_hold=bool(required),
                correct_hold_cells=len(actual & required),
                extra_hold_cells=len(actual - required),
                missed_hold_cells=len(required - actual),
                normalized_xy_diagnostic=max(
                    abs(x - y) for x, y in zip(scaled, expected)
                )
                <= 12,
            )
        )
    return out


if __name__ == "__main__":
    out = audit()
    for arm in (BASE, MODEL):
        rows = [r for r in out if r["model"] == arm]
        print(
            arm,
            len(rows),
            sum(r["high_nano_usd"] for r in rows) / 1e9,
            Counter(k for r in rows for k, v in r["checks"].items() if not v),
            "normalized boxes",
            sum(r["normalized_xy_diagnostic"] for r in rows),
        )
    if len(out) == 40:
        report = score(ROOT, "validation", RUN / "pairs.jsonl", None)
        for name, value in [("validation-audit", out), ("validation-score", report)]:
            (EVIDENCE / (name + ".json")).write_text(json.dumps(value, indent=2) + "\n")
