"""Scout135. Limit Claude to $15, Gemini to $6 and reserve $2 for Sol."""

import os
import sys
import time
import fcntl
import json
import httpx
import jsonschema
from pathlib import Path
from benchmarks.scripts import scout131 as old

g, m = old.g, old.m
g.RAW = g.ROOT / "output/fixtures/scout135"
g.E = g.ROOT / "docs/evals/evidence/110-claude56"
g.CAPS = {"ocr": 4000000000, "crop": 2000000000, "table": 0}
base = "https://api.anthropic.com/v1/messages"
wallet = g.E / "anthropic.json"


def freeze():
    old.freeze()
    rows = {}
    for slot, r in g.load(g.E / "matrix.json")["cases"].items():
        if r["model"] != g.NEON:
            continue
        _, b, _ = g.body_for(slot)
        (system,) = b["systemInstruction"]["parts"]
        (c,) = b["contents"]
        text, img = c["parts"]
        data = img["inlineData"]
        cfg = b["generationConfig"]
        for model, price in [("opus", 4), ("sonnet", 2)]:
            body = dict(
                model="claude-" + model + "-5-6",
                system=system["text"],
                max_tokens=65536 if "xhigh" in slot else 32768,
                messages=[
                    dict(
                        role="user",
                        content=[
                            dict(type="text", text=text["text"]),
                            dict(
                                type="image",
                                source=dict(
                                    type="base64",
                                    media_type=data["mimeType"],
                                    data=data["data"],
                                ),
                            ),
                        ],
                    )
                ],
                output_config=dict(
                    effort=cfg["thinkingConfig"]["thinkingLevel"].lower()
                ),
            )
            if "responseJsonSchema" in cfg:
                body["output_config"]["format"] = dict(
                    type="json_schema", schema=cfg["responseJsonSchema"]
                )
            name = model + "-" + slot.replace("-gemini-helium", "")
            raw = g.wire(body)
            g.secure(g.RAW / (name + ".wire"), raw)
            rows[name] = dict(
                slot=slot,
                sha=g.digest(raw),
                reserve=price * (106000 + body["max_tokens"] * 5),
                rate=price,
            )
    g.save(
        g.E / "claude-plan.json",
        dict(rows=rows, producer=g.digest(Path(__file__).read_bytes())),
    )
    g.save(wallet, dict(calls={}, closed=False))


def call(name):
    plan = g.load(g.E / "claude-plan.json")
    if plan["producer"] != g.digest(Path(__file__).read_bytes()):
        raise ValueError("code drift")
    r = plan["rows"][name]
    row, _, _ = g.body_for(r["slot"])
    raw = (g.RAW / (name + ".wire")).read_bytes()
    if g.digest(raw) != r["sha"]:
        raise ValueError("wire drift")
    body = json.loads(raw)
    headers = {
        "x-api-key": os.environ["ANTHROPIC_API_KEY"],
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    with (g.RAW / "ledger.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        w = g.load(wallet)
        calls = w["calls"]
        if (
            w["closed"]
            or name in calls
            or sum(c.get("cost", c["reserve"]) for c in calls.values()) + r["reserve"]
            > 15000000
        ):
            raise ValueError("budget/duplicate")
        resp = httpx.post(
            base + "/count_tokens",
            headers=headers,
            json={k: v for k, v in body.items() if k != "max_tokens"},
            timeout=60,
        )
        n = resp.json().get("input_tokens")
        print(name, resp.status_code, n, flush=True)
        if not n or n > (26000 if row["lane"] == "table" else 106000):
            print(resp.json().get("error", {}).get("message", "")[:220])
            g.save(
                g.E / (name + ".count.json"),
                dict(
                    status=resp.status_code,
                    n=n,
                    error=resp.json().get("error", {}).get("type"),
                ),
            )
            return
        a = calls[name] = dict(reserve=r["reserve"], count=n, status="pending")
        g.save(wallet, w)
        start = time.monotonic()
        try:
            res = httpx.post(base, content=raw, headers=headers, timeout=360)
            g.secure(g.RAW / (name + ".raw"), res.content)
            d = res.json()
            a.update(
                status=res.status_code,
                seconds=round(time.monotonic() - start, 3),
                sha=g.digest(res.content),
                served=d.get("model"),
                stop=d.get("stop_reason"),
            )
            if not res.is_success:
                print(d.get("error", {}).get("message", "")[:200])
                if res.status_code == 400:
                    a["cost"] = 0
                return
            u = d["usage"]
            a["usage"] = u
            i, o = u["input_tokens"], u["output_tokens"]
            if (
                u.get("cache_read_input_tokens")
                or u.get("cache_creation_input_tokens")
                or not (0 < i <= 106000 and 0 < o <= body["max_tokens"])
            ):
                raise ValueError("usage")
            a["cost"] = r["rate"] * (i + 5 * o)
            if (
                d["model"] != body["model"]
                or d.get("error")
                or d["stop_reason"] != "end_turn"
                or d["role"] != "assistant"
            ):
                return
            (answer,) = [p["text"] for p in d["content"] if p["type"] == "text"]
            if not answer.strip():
                raise ValueError("empty")
            if "format" in body["output_config"]:
                jsonschema.validate(
                    json.loads(answer), body["output_config"]["format"]["schema"]
                )
            g.secure(g.RAW / (name + ".txt"), answer.encode())
            a["eligible"] = row["lane"] != "table" or n == i
            if row["lane"] != "crop":
                score = m.semantic_score(row, answer)
                g.save(
                    g.E
                    / (name + (".score.json" if a["eligible"] else ".diagnostic.json")),
                    score,
                )
                print(str(score)[:320])
        finally:
            g.save(wallet, w)
            print(a, flush=True)


if __name__ == "__main__":
    if (g.E / "audit.json").exists():
        raise SystemExit("Attempt 110 is closed. Use scout135_audit.py offline.")
    if sys.argv[1] == "freeze":
        freeze()
    elif sys.argv[1] == "admit":
        g.admit()
    else:
        call(sys.argv[1])
