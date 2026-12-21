"""Single-use Scout 134 validation. The existence of the ledger blocks replay."""

import json
import os
import time
from pathlib import Path

import httpx

from benchmarks.scripts.table_sft_preflight import (
    BASE,
    EVIDENCE,
    GEMINI,
    INPUT_LIMIT,
    OUTPUT_LIMIT,
    ROOT,
    admit,
    compact,
    digest,
    freeze,
    requests,
)
from doc_web.literal_fidelity import SourcePageReview

RUN = Path("output/story282-live")
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{BASE}:"


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def save(path, value):
    with path.open("x") as stream:
        stream.write(compact(value) + "\n")


def gemini(folder, body):
    key = os.environ["DOC_WEB_GEMINI_API_KEY"]
    require(key and key == os.environ["GEMINI_API_KEY"], "owner wrapper required")
    with httpx.Client(
        headers={"x-goog-api-key": key}, timeout=180, follow_redirects=False
    ) as client:
        response = client.post(
            URL + "countTokens",
            json={"generateContentRequest": {"model": "models/" + BASE, **body}},
        )
        save(folder / "count.json", response.json())
        response.raise_for_status()
        count = response.json()["totalTokens"]
        require(type(count) is int and 0 < count <= INPUT_LIMIT, "count admission")
        save(
            folder / "reserved.json",
            {
                "count": count,
                "micro_usd": GEMINI,
                "body": digest(compact(body).encode()),
            },
        )
        start = time.monotonic()
        response = client.post(
            URL + "generateContent",
            content=compact(body).encode(),
            headers={"Content-Type": "application/json"},
        )
        seconds = time.monotonic() - start
        (folder / "native.json").write_bytes(response.content)
        save(folder / "timing.json", {"seconds": seconds, "http": response.status_code})
        response.raise_for_status()
        data = response.json()
    require(data["modelVersion"] == BASE, "identity mismatch")
    usage = data["usageMetadata"]
    prompt = usage["promptTokenCount"]
    visible = usage["candidatesTokenCount"]
    thought = usage.get("thoughtsTokenCount", 0)
    cache = usage.get("cachedContentTokenCount", 0)
    require(
        all(type(n) is int and n >= 0 for n in [prompt, visible, thought, cache])
        and cache <= prompt <= INPUT_LIMIT
        and visible + thought <= OUTPUT_LIMIT
        and usage["totalTokenCount"] == prompt + visible + thought,
        "usage invalid",
    )
    nano = (prompt - cache) * 300 + cache * 30 + (visible + thought) * 2500
    receipt = dict(
        model=BASE,
        counted_input=count,
        billed_input=prompt,
        visible=visible,
        thinking=thought,
        cached=cache,
        nano_usd=nano,
        seconds=seconds,
        matched=prompt == count,
        native_sha256=digest(response.content),
    )
    save(folder / "usage.json", receipt)
    print(receipt, flush=True)
    require(prompt == count, "input count mismatch, stop before Sol")
    (candidate,) = data["candidates"]
    require(candidate["finishReason"] == "STOP", "incomplete")
    text = "".join(
        p["text"] for p in candidate["content"]["parts"] if not p.get("thought")
    )
    prediction = SourcePageReview.model_validate_json(text).model_dump()
    save(folder / "prediction.json", prediction)
    return receipt, prediction


def opening():
    plan = freeze()
    require(
        plan == json.loads((EVIDENCE / "preflight.json").read_text()) and admit(0),
        "plan drift",
    )
    row = plan["requests"][0]
    body = requests(ROOT / row["image"])[BASE]
    require(
        digest(compact(body).encode()) == row["request_hashes"][BASE], "request drift"
    )
    RUN.mkdir(exist_ok=False)
    save(RUN / "plan.json", plan)
    folder = RUN / "101-gemini"
    folder.mkdir()
    gemini(folder, body)


def sol(folder, path):
    from modules.common.table_source_review import SourceOnlyReader
    from benchmarks.scripts.table_sft_preflight import MODEL

    require(
        os.environ["DOC_WEB_OPENAI_API_KEY"] == os.environ["OPENAI_API_KEY"],
        "owner required",
    )
    records = []
    reader = SourceOnlyReader(
        max_requests=1, budget_usd=0.5, ledger_path=folder / "ledger.json"
    )
    prediction = reader(path, records).model_dump()
    (r,) = records
    u = r["usage"]
    prompt, out = u["input_tokens"], u["output_tokens"]
    detail = u.get("input_tokens_details") or {}
    cached = detail.get("cached_tokens", 0)
    writes = detail.get("cache_write_tokens")
    require(
        0 <= cached <= prompt and (writes is None or 0 <= writes <= prompt - cached),
        "bad cache counts",
    )
    cold = (prompt - cached) * 2000 + cached * 100 + out * 10000
    lo = cold + (writes or 0) * 500
    hi = lo if writes is not None else cold + (prompt - cached) * 500
    receipt = dict(
        model=MODEL,
        counted_input=r["exact_input_tokens_before_dispatch"],
        billed_input=prompt,
        cached=cached,
        cache_write=writes,
        output=out,
        nano_usd=hi,
        low_nano_usd=lo,
        seconds=r["elapsed_seconds"],
        matched=True,
        native_sha256=r["native_response_sha256"],
    )
    save(folder / "usage.json", receipt)
    save(folder / "prediction.json", prediction)
    print(receipt, flush=True)
    return receipt, prediction


def pairs():
    from benchmarks.scripts.table_sft_preflight import MODEL, SOL

    plan = freeze()
    require(
        plan
        == json.loads((RUN / "plan.json").read_text())
        == json.loads((EVIDENCE / "preflight.json").read_text()),
        "plan drift",
    )
    seal = json.loads((EVIDENCE / "summary.json").read_text())["manifest"]
    spent = 0
    with (RUN / "pairs.jsonl").open("x") as fp:
        for index, row in enumerate(plan["requests"]):
            require(admit((spent + 999) // 1000), "budget stop")
            path = ROOT / row["image"]
            bodies = requests(path)
            require(digest(path.read_bytes()) == row["sha256"], "image drift")
            for model, tag in [(BASE, "gemini"), (MODEL, "sol")]:
                folder = RUN / (path.stem + "-" + tag)
                body = bodies[model]
                require(
                    digest(compact(body).encode()) == row["request_hashes"][model],
                    "body drift",
                )
                if index == 0 and model == BASE:
                    receipt = json.loads((folder / "usage.json").read_text())
                    require(
                        receipt["native_sha256"]
                        == digest((folder / "native.json").read_bytes())
                        and receipt["matched"]
                        and receipt["nano_usd"] == 858300
                        and json.loads((folder / "reserved.json").read_text())["body"]
                        == row["request_hashes"][model],
                        "opening invalid",
                    )
                    pred = json.loads((folder / "prediction.json").read_text())
                else:
                    folder.mkdir()
                    receipt, pred = (
                        gemini(folder, body) if model == BASE else sol(folder, path)
                    )
                require(
                    0
                    < receipt["nano_usd"]
                    <= (GEMINI if model == BASE else SOL) * 1000,
                    "reservation invalid",
                )
                spent += receipt["nano_usd"]
                line = dict(
                    **receipt,
                    sha256=row["sha256"],
                    manifest=seal,
                    prediction=pred,
                    usd=receipt.get("low_nano_usd", receipt["nano_usd"]) / 1e9,
                )
                fp.write(compact(line) + "\n")
                fp.flush()
            print(path.stem, spent / 1e9, flush=True)


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["--approved-opening"]:
        opening()
    elif sys.argv[1:] == ["--approved-validation"]:
        pairs()
    else:
        raise SystemExit("explicit approval required")
