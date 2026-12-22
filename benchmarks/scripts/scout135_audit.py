"""Offline validation of native receipts and assisted detector proposals only."""

import json
import sys
import jsonschema
from pathlib import Path
import numpy as np
from PIL import Image
from benchmarks.scripts.scout135 import g, m, wallet
from benchmarks.scripts.scout119_crop_audit import PRIOR, CAPTIONS_011, get_assert
from modules.extract.crop_illustrations_guided_v1.main import _parse_gemini_box
from tools.hydrogen_detector_094_runtime import HIGHRES


def geometry(data):
    rows = data["regions"] if isinstance(data, dict) else data
    boxes = []
    src = HIGHRES / "Image011.jpg"
    truth = g.load(PRIOR)
    assert g.digest(src.read_bytes()) == truth["source_sha256"]
    dark = np.asarray(Image.open(src).convert("L")) < 100
    h, w = dark.shape
    covered = np.zeros(dark.shape, dtype=bool)
    for r in rows:
        box = _parse_gemini_box(r) or r["image_box"]
        x, y, u, v = [box[k] for k in ("x0", "y0", "x1", "y1")]
        assert 0 <= x < u <= 1 and 0 <= y < v <= 1
        boxes.append(dict(bbox=[x, y, u, v], description="proposal"))
        covered[int(y * h) : int(v * h), int(x * w) : int(u * w)] = True

    def count(roi, mask):
        x, y, u, v = roi
        return int((mask[y:v, x:u] & dark[y:v, x:u]).sum())

    return dict(
        proposals=boxes,
        descriptive_only=get_assert(
            json.dumps(dict(images=boxes)), {"vars": {"golden_key": "Image011"}}
        ),
        loss={
            r["name"]: count(r["source_roi_half_open_xyxy"], ~covered)
            for r in truth["rois"]
        },
        caption={k: count(v, covered) for k, v in CAPTIONS_011.items()},
    )


def audit():
    a = g.load(wallet)
    b = g.load(g.E / "ledger.json")
    plan = g.load(g.E / "claude-plan.json")
    stats = {}
    cost = 0
    for name, r in a["calls"].items():
        raw = (g.RAW / (name + ".raw")).read_bytes()
        assert g.digest(raw) == r["sha"] and r["eligible"]
        data = json.loads(raw)
        p = plan["rows"][name]
        _, original, _ = g.body_for(p["slot"])
        request = (g.RAW / (name + ".wire")).read_bytes()
        assert g.digest(request) == p["sha"]
        body = json.loads(request)
        assert body["model"] == data["model"] and data["stop_reason"] == "end_turn"
        assert body["system"] == original["systemInstruction"]["parts"][0]["text"]
        q, img = body["messages"][0]["content"]
        qa, imga = original["contents"][0]["parts"]
        assert (
            q["text"] == qa["text"]
            and img["source"]["data"] == imga["inlineData"]["data"]
        )
        u = data["usage"]
        assert (
            (u["input_tokens"] + 5 * u["output_tokens"]) * p["rate"]
            == r["cost"]
            <= r["reserve"]
        )
        cost += r["cost"] * 1000
        (answer,) = [x["text"] for x in data["content"] if x["type"] == "text"]
        if name.endswith("diagnostic"):
            jsonschema.validate(
                json.loads(answer), original["generationConfig"]["responseJsonSchema"]
            )
        if "runtime" in name:
            stats[name] = geometry(json.loads(answer))
        else:
            assert m.semantic_score(g.body_for(p["slot"])[0], answer) == g.load(
                g.E / (name + ".score.json")
            )
    assert cost <= 15000000000
    for r in b["calls"]:
        name = r["attempt"]
        raw = (g.ROOT / r["response"]).read_bytes()
        assert g.digest(raw) == r["response_sha256"]
        row, body, _ = g.body_for(name)
        assert (
            g.rated_cost(r["model"], body, json.loads(raw))
            == r["cost_nanousd"]
            <= r["reserve_nanousd"]
        )
        cost += r["cost_nanousd"]
        if r["confidence"] == "contract-stop":
            assert r["finish"] == ["MAX_TOKENS"] and name.startswith("runtime")
            continue
        assert r["confidence"] == "eligible"
        answer = g.parse(r["model"], body, json.loads(raw))
        if "runtime" in name:
            from benchmarks.scorers.image_crop_scorer import _parse_json

            stats[name] = geometry(_parse_json(answer))
        else:
            assert m.semantic_score(row, answer) == g.load(g.E / (name + ".score.json"))
    print(stats, cost)
    manifest = {
        str(p.relative_to(g.ROOT)): dict(
            size=p.stat().st_size, sha=g.digest(p.read_bytes())
        )
        for p in [*g.RAW.iterdir(), *Path(__file__).parent.glob("scout135*.py")]
        if p.is_file()
    }
    if a["closed"] and b["closed"]:
        sealed = g.load(g.E / "audit.json")
        assert sealed["nanousd"] == cost and sealed["proposals_only"] == stats
        return
    if "close" in sys.argv:
        assert cost <= 23000000000 and len(a["calls"]) == 8 and len(b["calls"]) == 4
        g.save(
            g.E / "audit.json",
            dict(proposals_only=stats, nanousd=cost, artifacts=manifest),
        )
        g.save(wallet, {**a, "closed": True})
        g.save(g.E / "ledger.json", {**b, "closed": True})


if __name__ == "__main__":
    audit()
