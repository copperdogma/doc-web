"""Recompute Scout129 scores, accounting and assisted crop audit from saved receipts."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from benchmarks.scripts import scout119_crop_audit as audit, scout129_resumed as run  # noqa: E402


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    matrix = run.load(run.E / "matrix.json")
    for name, expected in matrix["files"].items():
        path = ROOT / name
        if run.digest(path.read_bytes()) != expected:
            path = run.RAW / "producing-code" / f"{expected}-{path.name}"
        require(run.digest(path.read_bytes()) == expected, f"producer {name} custody failure")
    for slot in matrix["cases"]:
        run.body_for(matrix, slot)

    total = 0
    calls = 0
    known_provider = 0.0
    for lane, cap in run.CAPS.items():
        wallet = run.load(run.E / f"wallet-{lane}.json")
        require(wallet["closed"] and wallet["cap_nanousd"] == cap, f"{lane}: wallet")
        require(wallet["unknown_reserved_nanousd"] == 0, f"{lane}: unresolved reservations")
        paid = 0
        for call in wallet["calls"]:
            row, raw = run.body_for(matrix, call["slot"])
            require(row["digest"] == call["request_sha256"], f"{call['slot']}: request")
            base = run.RAW / call["attempt"]
            response = base.with_suffix(".response.json").read_bytes()
            require(run.digest(response) == call["response_sha256"], f"{call['slot']}: response")
            raw_response = json.loads(response)
            model = call["model"]
            if model == run.MODEL:
                receipt = run.load(base.with_suffix(".generation.json"))["data"]
                text = run.validate_router(raw_response, receipt, json.loads(raw))
                cost = run.router_charge(receipt)
                known_provider += receipt["total_cost"]
            else:
                text = run.validate_google(model, raw_response, json.loads(raw))
                cost = run.google_charge(model, raw_response)
                known_provider += cost / 10**9
            require(cost == call["cost_nanousd"] <= call["reservation"], f"{call['slot']}: charge")
            require(text == base.with_suffix(".answer.txt").read_text(), f"{call['slot']}: exact answer")
            paid += cost
            calls += 1
        require(paid == wallet["accounted_known_nanousd"] <= cap, f"{lane}: totals")
        total += paid

    for arm, expected in (("ds", 0.914901), ("hydrogen", 0.987396), ("flash", 0.981322)):
        name = f"ocr-barney-{arm}"
        answer = (run.RAW / f"{name}.answer.txt").read_text()
        result = run.score_ocr("barney", answer)
        require(result["ratio"] == expected and result["metadata_first"], f"{arm}: OCR score drift")
        require(result == run.load(run.E / f"{name}.score.json"), f"{arm}: OCR stored result drift")

    caption_ids = set()
    stage = "02_crop_illustrations_guided_v1"
    runs = {"candidate": "scout129-ds1214-crop-p12-candidate",
            "candidate-replay": "scout129-ds1214-crop-p12-candidate-replay"}
    hashes = {}
    for arm, name in runs.items():
        folder = ROOT / "output/runs" / name / stage
        rows = [json.loads(line) for line in (folder / "illustration_manifest.jsonl").read_text().splitlines()]
        rows = [row for row in rows if row["source_page"] == 12]
        require(len(rows) == 4, f"{arm}: expected four actual final crops")
        require({row["detector_model"] for row in rows} ==
                {run.MODEL}, f"{arm}: final model provenance")
        hashes[arm] = [hashlib.sha256((folder / "images" / row["filename"]).read_bytes()).hexdigest()
                       for row in rows]
        caption_ids.update(row["caption_request_id"] for row in rows)
    require(len(caption_ids) == 1 and None not in caption_ids, "shared genuine caption receipt")
    require(hashes["candidate"] == hashes["candidate-replay"], "candidate offline crop pixels differ")

    controls = []
    for suffix, log in [("", "control.log"), ("-recovery", "control-replay.log")]:
        record = run.load(run.RAW / f"runtime-12-control-detector-4{suffix}.response.json")
        message = (run.RAW / log).read_text()
        require("no valid boxes parsed" in message and "both arms must share one genuine caption" in message,
                "control runtime error")
        controls.append(record)
    require(controls[0]["responseId"] != controls[1]["responseId"], "control identity")
    require((run.RAW / "runtime-12-control-detector-4.answer.txt").read_bytes() ==
            (run.RAW / "runtime-12-control-detector-4-recovery.answer.txt").read_bytes(),
            "different format failure")
    for arm in ("candidate",):
        picture = next(run.E.glob(f"{runs[arm]}-pixels.json"))
        established = run.load(picture)
        old_args = sys.argv
        saved_path = audit.E
        # Audit writes only under the ignored run, then compare immutable
        # committable metrics. No provider calls or changes to the source.
        try:
            audit.E = run.RAW
            sys.argv = ["audit", runs[arm], "12"]
            audit.main()
            measured = run.load(run.RAW / picture.name)
        finally:
            audit.E = saved_path
            sys.argv = old_args
        require(measured == established, f"{arm}: pixel audit drift")

    print(json.dumps({"paid_calls": calls, "provider_usd": round(known_provider, 8),
                      "accounted_nanousd": total, "unknown_nanousd": 0,
                      "shared_caption_receipts": len(caption_ids), "crop_hashes": hashes}, indent=2))


if __name__ == "__main__":
    main()
