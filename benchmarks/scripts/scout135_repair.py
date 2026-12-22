"""Attempt 110 wire corrections, preserving prior count attempts."""

import sys
import base64
from benchmarks.scripts.scout135 import g, call


def diagnostic(x):
    if isinstance(x, dict):
        bounds = {
            k: x.pop(k)
            for k in ("minItems", "maxItems", "minimum", "maximum", "minLength")
            if k in x
        }
        if bounds:
            x["description"] = str(bounds)
        for child in x.values():
            diagnostic(child)
    elif isinstance(x, list):
        for child in x:
            diagnostic(child)


if __name__ == "__main__":
    if (g.E / "audit.json").exists():
        raise SystemExit("Attempt 110 is closed. Use scout135_audit.py offline.")
    name = sys.argv[1]
    stage = sys.argv[2]
    p = g.E / "claude-plan.json"
    plan = g.load(p)
    r = plan["rows"][name]
    new = name + "-" + stage
    b = g.load(g.RAW / (name + ".wire"))
    if "runtime" in name:
        im = b["messages"][0]["content"][1]["source"]
        assert base64.b64decode(im["data"]).startswith(bytes.fromhex("ffd8ff"))
        im["media_type"] = "image/jpeg"
    if stage == "diagnostic":
        diagnostic(b["output_config"]["format"]["schema"])
    raw = g.wire(b)
    g.secure(g.RAW / (new + ".wire"), raw)
    plan["rows"][new] = {**r, "sha": g.digest(raw)}
    g.save(p, plan)
    call(new)
