"""Controls only. Shared serial Google reservation ledger."""

from benchmarks.scripts.scout135 import g, m
import httpx
import sys


def admit():
    rows = {}
    for slot, r in g.load(g.E / "matrix.json")["cases"].items():
        if r["model"] == g.NEON or not slot.startswith(("barney", "runtime-12-")):
            continue
        row, b, _ = g.body_for(slot)
        res = httpx.post(
            g.HOST + row["model"] + ":countTokens",
            headers=g.key_headers(),
            json={"generateContentRequest": {"model": "models/" + row["model"], **b}},
            timeout=60,
        )
        n = res.json().get("totalTokens")
        print(slot, res.status_code, n, flush=True)
        rows[slot] = dict(
            count=n,
            request_sha256=row["sha256"],
            admitted=bool(n and 0 < n < 26000 and res.is_success),
        )
    g.save(g.E / "admission.json", rows)


if __name__ == "__main__":
    if (g.E / "audit.json").exists():
        raise SystemExit("Attempt 110 is closed. Use scout135_audit.py offline.")
    if sys.argv[1] == "admit":
        admit()
    else:
        for slot in sys.argv[1:]:
            r = g.send(slot)
            print(r["confidence"], r["cost_nanousd"], flush=True)
            if r["confidence"] == "eligible" and r["lane"] == "ocr":
                score = m.semantic_score(
                    r, (g.RAW / (slot + ".answer.txt")).read_text()
                )
                g.save(g.E / (slot + ".score.json"), score)
                print(score["ratio"], flush=True)
