"""One Flash Preview output allowance recovery."""

from benchmarks.scripts.scout135 import g

if __name__ == "__main__":
    if (g.E / "audit.json").exists():
        raise SystemExit("Attempt 110 is closed. Use scout135_audit.py offline.")
    slot = "runtime-12-control-detector-4"
    row, b, _ = g.body_for(slot)
    original = g.load(g.E / "ledger.json")["calls"][-1]
    assert original["attempt"] == slot and original["finish"] == ["MAX_TOKENS"]
    b["generationConfig"]["maxOutputTokens"] = 16384
    raw = g.wire(b)
    name = slot + "-16k"
    p = g.RAW / (name + ".request.json")
    g.secure(p, raw)
    matrix = g.load(g.E / "matrix.json")
    matrix["cases"][name] = dict(
        row,
        sha256=g.digest(raw),
        request=str(p.relative_to(g.ROOT)),
        reserve_nanousd=g.slot_reserve(g.FLASH, b),
    )
    g.save(g.E / "matrix.json", matrix)
    import httpx

    r = httpx.post(
        g.HOST + g.FLASH + ":countTokens",
        headers=g.key_headers(),
        json={"generateContentRequest": {"model": "models/" + g.FLASH, **b}},
        timeout=60,
    )
    n = r.json()["totalTokens"]
    assert r.is_success and 0 < n <= 26000
    receipts = g.load(g.E / "admission.json")
    receipts[name] = dict(count=n, request_sha256=g.digest(raw), admitted=True)
    g.save(g.E / "admission.json", receipts)
    print(g.send(name)["confidence"])
