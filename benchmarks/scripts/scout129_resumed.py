"""Frozen Doc Web owner matrix and independent Scout 129 spend admission."""
from __future__ import annotations

import argparse
import base64
from decimal import Decimal, ROUND_CEILING
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import sys
import time

import httpx
import jsonschema
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from benchmarks.scripts import hydrogen_native  # noqa: E402
from benchmarks.scripts.scout116_doc_web_score import score_ocr  # noqa: E402
from benchmarks.scorers import handwritten_notes_transcription as htr  # noqa: E402
from modules.extract.ocr_ai_gpt51_v1.main import _extract_ocr_metadata, sanitize_html  # noqa: E402

E = ROOT / "docs/evals/evidence/107-ds1214-upstream"
RAW = ROOT / "output/fixtures/scout129-ds1214-resumed"
OLD = ROOT / "docs/evals/evidence/094-hydrogen/rendered"
MODEL = "deepseek/deepseek-v4.1-flash-20261214"
ALIAS = "deepseek/deepseek-v4.1-flash-1214"
HYDROGEN = "gemini-4-hydrogen"
FLASH = "gemini-3.8-flash"
DETECT = "gemini-3-flash-preview"
OR = "https://openrouter.ai/api/v1/"
GOOGLE = "https://generativelanguage.googleapis.com/v1beta/models/"
CAPS = {"ocr": 5_000_000_000, "crop": 3_000_000_000, "table": 0}
# Include up to 8% credit purchasing overhead on Router settled/held costs.
ROUTER_RESERVE = 385_000_000  # ceil(USD0.3538944 × 1.08), padded
BOUNDS = {HYDROGEN: (26000, 65536, 1500, 75, 7500, 540_000_000),
          FLASH: (26000, 65536, 750, 75, 3750, 270_000_000),
          DETECT: (106000, 32768, 500, 50, 3000, 160_000_000)}
ROUTE = {
    "only": ["deepseek"], "order": ["deepseek"], "allow_fallbacks": False,
    "require_parameters": True,
    "max_price": {"prompt": 0.30, "completion": 1.20},
}
CONTROLS = (HYDROGEN, FLASH, DETECT)


def load(path):
    return json.loads(path.read_bytes())


def save(path, obj):
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w") as stream:
        tmp.chmod(0o600)
        json.dump(obj, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    tmp.replace(path)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode()


def secure(path, raw):
    with path.open("xb") as stream:
        path.chmod(0o600)
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def chat(google, *, schema=False):
    system, = google["systemInstruction"]["parts"]
    text, image = google["contents"][0]["parts"]
    inline = image["inlineData"]
    standard = base64.b64encode(base64.b64decode(inline["data"], altchars=b"-_", validate=True)).decode()
    body = {
        "model": ALIAS,
        "messages": [{"role": "system", "content": system["text"]},
                     {"role": "user", "content": [
                         {"type": "text", "text": text["text"]},
                         {"type": "image_url", "image_url": {
                             "url": f'data:{inline["mimeType"]};base64,{standard}'}},
                     ]}],
        "reasoning": {"effort": "high"}, "max_tokens": 32768, "stream": False,
        "provider": ROUTE, "usage": {"include": True},
    }
    if schema:
        body["response_format"] = {"type": "json_schema", "json_schema": {
            "name": "doc_web_assisted_crop_detector", "strict": True,
            "schema": google["generationConfig"]["responseJsonSchema"]}}
    return body


def freeze():
    from tools import neon_detector_099_runtime as crop
    rows = {}

    def put(slot, lane, case, model, body, inline, reserve):
        raw = compact(body)
        data = base64.b64decode(inline["data"], altchars=b"-_", validate=True)
        with Image.open(io.BytesIO(data)) as source:
            size = list(source.size)
        path = RAW / f"{slot}.request.json"
        secure(path, raw)
        rows[slot] = {"lane": lane, "case": case, "model": model,
                      "path": str(path.relative_to(ROOT)), "digest": digest(raw),
                      "image_digest": digest(data), "image_size": size, "reserve": reserve}

    for case in ("barney", "alverson", "wills"):
        prefix = case if case != "wills" else "barney"
        google_shape = load(OLD / f"ocr-{prefix}-candidate.json")
        inline = google_shape["contents"][0]["parts"][1]["inlineData"]
        if case == "wills":
            inline.update(mimeType="image/jpeg", data=base64.b64encode((RAW / "loc-wills.jpg").read_bytes()).decode())
        put(f"ocr-{case}-ds", "ocr", case, MODEL, chat(google_shape), inline, ROUTER_RESERVE)
        put(f"ocr-{case}-hydrogen", "ocr", case, HYDROGEN, google_shape, inline, BOUNDS[HYDROGEN][-1])
        flash_shape = load(OLD / f"ocr-{prefix}-control.json")
        flash_shape["contents"][0]["parts"][1]["inlineData"] = inline
        if flash_shape["contents"] != google_shape["contents"] or flash_shape["systemInstruction"] != google_shape["systemInstruction"]:
            raise ValueError("OCR case controls diverge in source or prompt")
        put(f"ocr-{case}-flash", "ocr", case, FLASH, flash_shape, inline, BOUNDS[FLASH][-1])

    for case in crop.capture_matrix():
        slot = case["slot"]
        google_shape = json.loads(case["body_bytes"])
        inline = google_shape["contents"][0]["parts"][1]["inlineData"]
        if case["role"] == "caption":
            google_shape["generationConfig"]["maxOutputTokens"] = 8192
        if case["pipeline"] == "candidate":
            put(slot, "crop", case["page"], MODEL, chat(google_shape, schema=True), inline, ROUTER_RESERVE)
        else:
            put(slot, "crop", case["page"], DETECT, google_shape, inline, BOUNDS[DETECT][-1])
        if rows[slot]["image_digest"] != case["source_sha256"]:
            raise ValueError("encoded crop source differs from original")
    prior = load(ROOT / "docs/evals/evidence/099-neon/matrix.json")["cases"]
    for name, row in rows.items():
        if row["lane"] == "crop" and row["model"] == DETECT and row["digest"] != prior[name]["sha256"]:
            raise ValueError(f"Flash control or original drift for {name}")
    if rows["runtime-12-candidate-detector-4"]["image_size"] != [5100, 6600]:
        raise ValueError("Image011 must use native 5100×6600")
    hashed = [Path(__file__), ROOT / "tools/scout129_resumed_crop_runtime.py",
              ROOT / "benchmarks/scripts/scout119_doc_web.py",
              ROOT / "tools/neon_detector_099_runtime.py",
              ROOT / "tools/hydrogen_detector_094_runtime.py",
              ROOT / "modules/extract/crop_illustrations_guided_v1/main.py",
              ROOT / "benchmarks/scorers/handwritten_notes_transcription.py",
              ROOT / "benchmarks/scripts/scout119_crop_audit.py",
              E / "wills-page-1-golden.txt", E / "sources.json",
              ROOT / "testdata/handwritten-notes-barney-real.txt",
              ROOT / "testdata/handwritten-notes-alverson-real.txt"]
    save(E / "matrix.json", {"cases": rows, "caps_nanousd": CAPS,
         "files": {str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in hashed},
         "reservation_planned_nanousd": {
             "ocr": 4 * (ROUTER_RESERVE + BOUNDS[HYDROGEN][-1] + BOUNDS[FLASH][-1]),
             "crop": 4 * ROUTER_RESERVE + 6 * BOUNDS[DETECT][-1], "table": 0}})
    for lane in CAPS:
        save(E / f"wallet-{lane}.json", {"closed": False, "calls": [], "cap_nanousd": CAPS[lane]})


def credentials(model):
    if model == MODEL:
        return {"Authorization": "Bearer " + os.environ["DOC_WEB_OPENROUTER_API_KEY"],
                "X-OpenRouter-Metadata": "enabled"}
    return {"x-goog-api-key": os.environ["DOC_WEB_GEMINI_API_KEY"]}


def body_for(matrix, slot):
    row = matrix["cases"][slot]
    raw = (ROOT / row["path"]).read_bytes()
    if digest(raw) != row["digest"]:
        raise ValueError(f"frozen request changed: {slot}")
    return row, raw


def preflight():
    matrix = load(E / "matrix.json")
    result = {"controls": {}, "counts": {}}
    with httpx.Client(timeout=35, follow_redirects=False) as client:
        hdr = credentials(MODEL)
        key = client.get(OR + "key", headers=hdr)
        account = client.get(OR + f"models/{ALIAS}/endpoints", headers=hdr)
        account.raise_for_status()
        result["account_visible"] = [x["tag"] for x in account.json()["data"]["endpoints"]]
        endpoints = client.get(OR + f"models/{ALIAS}/endpoints")
        zdr = client.get(OR + "endpoints/zdr", headers=hdr)
        prices = client.get("https://ai.google.dev/gemini-api/docs/pricing.md")
        result["google_price_page_status"] = prices.status_code
        result["key_status"] = key.status_code
        result["endpoints_status"] = endpoints.status_code
        result["zdr_status"] = zdr.status_code
        for response in (key, endpoints, zdr):
            response.raise_for_status()
        ep, = [r for r in endpoints.json()["data"]["endpoints"] if r["tag"] == "deepseek" and r["name"].endswith(MODEL)]
        zr = [r for r in zdr.json()["data"] if r["tag"] == "deepseek" and r["model_id"] == ALIAS]
        price = ep["pricing"]
        if not (ep["status"] == 0
                and ep["context_length"] <= 1048576 and ep["max_completion_tokens"] >= 32768
                and Decimal(price["prompt"]) <= Decimal("0.0000003")
                and Decimal(price["completion"]) <= Decimal("0.0000012")
                and not any(Decimal(price.get(k, 0)) for k in ("request", "image", "input_cache_write"))
                and {"reasoning", "structured_outputs", "max_tokens"} <= set(ep["supported_parameters"])):
            raise ValueError("DeepSeek route no longer meets the frozen configuration")
        result["exact_route"] = {k: ep.get(k) for k in ("name", "tag", "pricing", "supported_parameters", "context_length", "max_completion_tokens", "max_prompt_tokens")}
        result["zdr_match"] = bool(zr)
        for model in CONTROLS:
            req = client.get(GOOGLE + model, headers=credentials(model))
            d = req.json()
            result["controls"][model] = {"status": req.status_code, "identity": d.get("name"),
                                         "methods": d.get("supportedGenerationMethods")}
        for slot in matrix["cases"]:
            row, raw = body_for(matrix, slot)
            model = row["model"]
            if model == MODEL:
                continue
            if result["controls"][model]["identity"] != f"models/{model}":
                continue
            req = client.post(GOOGLE + model + ":countTokens", headers=credentials(model),
                              json={"generateContentRequest": {"model": f"models/{model}", **json.loads(raw)}})
            count = req.json().get("totalTokens")
            result["counts"][slot] = {"status": req.status_code, "count": count, "digest": row["digest"],
                                     "admitted": req.is_success and type(count) is int and 0 < count <= BOUNDS[model][0]}
            save(E / "preflight.json", result)
            print(slot, req.status_code, count, flush=True)
    save(E / "preflight.json", result)


def or_receipt(raw, client, headers, raw_base):
    req = client.get(OR + "generation", headers=headers, params={"id": raw["id"]})
    for index, pause in enumerate((2, 4, 8)):
        if req.status_code != 404:
            break
        secure(raw_base.with_suffix(f".generation-pending-{index}.json"), req.content)
        time.sleep(pause)
        req = client.get(OR + "generation", headers=headers, params={"id": raw["id"]})
    secure(raw_base.with_suffix(".generation.json"), req.content)
    req.raise_for_status()
    return req.json()["data"]


def router_charge(stats):
    cost = stats.get("total_cost")
    if type(cost) not in (int, float) or not 0 <= cost:
        return None
    return int((Decimal(str(cost)) * Decimal("1.08") * 10**9).to_integral_value(rounding=ROUND_CEILING))


def google_charge(model, d):
    usage = d.get("usageMetadata", {})
    values = [usage.get("promptTokenCount"), usage.get("candidatesTokenCount", 0),
              usage.get("thoughtsTokenCount", 0), usage.get("cachedContentTokenCount", 0)]
    if any(type(n) is not int or n < 0 for n in values):
        return None
    prompt, visible, thinking, cached = values
    input_bound, output_bound, cold, cache, generated, _ = BOUNDS[model]
    if not 0 <= cached <= prompt <= input_bound or visible + thinking > output_bound:
        return None
    return (prompt - cached) * cold + cached * cache + (visible + thinking) * generated


def validate_router(d, stats, body):
    served = {d.get("model"), stats.get("model")}
    canonical_alias = served <= {ALIAS, MODEL} and MODEL in served
    # If OpenRouter normalizes both receipt IDs to its public canonical alias,
    # only the exact fresh catalog row plus DeepSeek's own upstream identity can
    # establish the dated arm. Do not assume an alias alone is a snapshot.
    upstream = stats.get("upstream_model") or stats.get("provider_model")
    provider_responses = stats.get("provider_responses") or []
    has_dated_receipt = any(str(item.get("model_permaslug", "")).endswith("deepseek-v4.1-flash-20261214")
                            for item in provider_responses if isinstance(item, dict))
    dated_upstream = has_dated_receipt or bool(upstream and str(upstream).endswith("deepseek-v4.1-flash-20261214"))
    if not canonical_alias and not (served == {ALIAS} and dated_upstream):
        raise ValueError(f"exact served checkpoint unverified: {served}, upstream={upstream}")
    provider_names = [str(stats.get("provider_name", "")), str(d.get("provider", ""))]
    if not provider_names[0] or any(x.lower().replace(" ", "") != "deepseek" for x in provider_names if x):
        raise ValueError("wrong or missing pinned provider")
    if stats.get("cancelled") is True or stats.get("finish_reason") != "stop":
        raise ValueError(f"generation receipt not terminal success: {stats.get('finish_reason')}")
    choice, = d["choices"]
    if choice["finish_reason"] != "stop" or choice.get("error") or choice["message"].get("refusal"):
        raise ValueError(f"call not terminal success: {choice.get('finish_reason')}")
    usage = d["usage"]
    native_input = stats.get("native_tokens_prompt")
    native_output = stats.get("native_tokens_completion")
    output = usage.get("completion_tokens")
    if any(type(n) is not int or n <= 0 for n in (native_input, native_output, output)):
        raise ValueError("missing exact usage")
    if native_input > 1048576 or max(native_output, output) > 32768:
        raise ValueError("usage outside approved combined bounds")
    text = choice["message"]["content"]
    if not isinstance(text, str) or not text.strip():
        raise ValueError("missing visible assistant content")
    thinking = usage.get("completion_tokens_details", {}).get("reasoning_tokens", 0)
    if not (0 <= thinking < output and usage["prompt_tokens"] == native_input and output == native_output
            and usage["total_tokens"] == native_input + output and stats["total_cost"] == usage["cost"]
            and not d.get("error") and 0 < len(text.encode()) <= 64 * (output-thinking)):
        raise ValueError("unreconciled usage or error")
    if "response_format" in body:
        jsonschema.validate(json.loads(text), body["response_format"]["json_schema"]["schema"])
    return text


def validate_google(model, data, body):
    if model != FLASH:
        return hydrogen_native.parse(data, model, body["generationConfig"].get("responseJsonSchema"))
    if data.get("modelVersion") != FLASH:
        raise ValueError("Gemini Flash control served another identity")
    candidate, = data["candidates"]
    if candidate.get("finishReason") != "STOP" or candidate["content"].get("role") != "model":
        raise ValueError("Flash control response is incomplete")
    text = "".join(part["text"] for part in candidate["content"]["parts"] if not part.get("thought"))
    if not text.strip():
        raise ValueError("Flash control visible text empty")
    return text


def send(slot, *, recovery=False):
    matrix = load(E / "matrix.json")
    if any(digest((ROOT / name).read_bytes()) != sha for name, sha in matrix["files"].items()):
        raise ValueError("frozen producer or oracle changed")
    row, raw = body_for(matrix, slot)
    body = json.loads(raw)
    model, lane = row["model"], row["lane"]
    preflight = load(E / "preflight.json")
    if model != MODEL and not preflight["counts"].get(slot, {}).get("admitted"):
        raise ValueError("reference exact input did not pass bounded admission")
    if preflight["key_status"] != 200 or preflight["exact_route"]["tag"] != "deepseek":
        raise ValueError("approved current route unqualified")
    headers = credentials(model)
    attempt = slot + ("-recovery" if recovery else "")
    wallet = E / f"wallet-{lane}.json"
    with (RAW / f"{lane}.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        ledger = load(wallet)
        calls = ledger["calls"]
        if ledger["closed"] or any(r["state"] == "pending" for r in calls):
            raise ValueError("wallet closed or unresolved POST")
        if any(r["attempt"] == attempt for r in calls):
            raise ValueError("duplicate POST")
        if recovery:
            failed = next((r for r in calls if r["attempt"] == slot), {})
            if failed.get("state") != "recoverable" or any(r["attempt"].endswith("-recovery") for r in calls):
                raise ValueError("one recovery, only after confirmed recoverable transport failure")
        if "-caption-" in slot and any(r["slot"].startswith(slot.rsplit("-", 1)[0] + "-") for r in calls) and not recovery:
            raise ValueError("both arms must share one genuine caption source/count per page")
        used = sum(r["cost_nanousd"] if r["cost_nanousd"] is not None else r["reservation"] for r in calls)
        if used + row["reserve"] > CAPS[lane] or shutil.disk_usage(RAW).free < 512 * 2**20:
            raise ValueError("wallet or disk admission failed")
        event = {"attempt": attempt, "slot": slot, "model": model, "request_sha256": row["digest"],
                 "reservation": row["reserve"], "cost_nanousd": None, "state": "pending"}
        calls.append(event)
        save(wallet, ledger)
        base = RAW / attempt
        started = time.monotonic()
        try:
            with httpx.Client(timeout=httpx.Timeout(600, connect=25), follow_redirects=False) as client:
                response = client.post(OR + "chat/completions" if model == MODEL else GOOGLE + model + ":generateContent",
                                       headers={**headers, "Content-Type": "application/json"}, content=raw)
                event["latency_ms"] = round((time.monotonic() - started) * 1000, 2)
                event["http"] = response.status_code
                event["retry_after"] = response.headers.get("retry-after")
                secure(base.with_suffix(".response.json"), response.content)
                event["response_sha256"] = digest(response.content)
                d = response.json()
                if model == MODEL and d.get("id"):
                    stats = or_receipt(d, client, headers, base)
                    event["cost_nanousd"] = router_charge(stats)
                    event["provider_cost_usd"] = stats.get("total_cost")
                    event["served"] = {"chat": d.get("model"), "generation": stats.get("model"),
                        "provider": stats.get("provider_name"), "upstream": stats.get("upstream_model")}
                    event["usage"] = d.get("usage")
                    text = validate_router(d, stats, body)
                elif model != MODEL and d.get("usageMetadata"):
                    event["cost_nanousd"] = google_charge(model, d)
                    event["served"] = d.get("modelVersion")
                    event["usage"] = d.get("usageMetadata")
                    text = validate_google(model, d, body)
                else:
                    event["error_code"] = d.get("error", {}).get("code")
                    event["error_message"] = str(d.get("error", {}).get("message", ""))[:500]
                    if model == MODEL and not any(k in d for k in ("usage", "choices", "id")) and d.get("error"):
                        event["cost_nanousd"] = 0
                        event["billing"] = "https://openrouter.ai/pricing"
                        event["limit_source"] = d["error"].get("metadata", {}).get("limit_source")
                        if response.status_code in (429, 502, 503, 504):
                            event["state"] = "recoverable"
                    elif model == MODEL and response.status_code in (400, 401, 402, 403, 404, 422, 429, 503) and not d.get("error", {}).get("metadata", {}).get("provider_name"):
                        event["cost_nanousd"] = 0  # predispatch Router error, no generation ID or provider
                        if response.status_code in (429, 503):
                            event["state"] = "recoverable"
                    raise ValueError("provider rejected request or omitted usage")
            if event["cost_nanousd"] is None or event["cost_nanousd"] > row["reserve"]:
                raise ValueError("cost did not reconcile within admitted reservation")
            secure(base.with_suffix(".answer.txt"), text.encode())
            event["state"] = "eligible"
        except (ValueError, httpx.HTTPError, KeyError, TypeError, jsonschema.ValidationError) as exc:
            event["state"] = "blocked" if event["state"] == "pending" else event["state"]
            event["failure"] = f"{type(exc).__name__}: {exc}"[:500]
        finally:
            save(wallet, ledger)
    print(json.dumps(event, ensure_ascii=False), flush=True)
    return event


def score(slot):
    lane, case, _ = slot.split("-")
    if lane != "ocr":
        raise ValueError("crop score requires the actual driver")
    call = next(r for r in reversed(load(E / "wallet-ocr.json")["calls"]) if r["slot"] == slot)
    if call["state"] != "eligible":
        raise ValueError("only fully admitted owner answers are scoreable")
    raw = (RAW / (call["attempt"] + ".answer.txt")).read_text()
    if case == "wills":
        clean, metadata, tag, warning = _extract_ocr_metadata(raw)
        text = htr.html_to_text(sanitize_html(clean))
        expected = (E / "wills-page-1-golden.txt").read_text()
        result = {**htr.score_text_pair(expected, text), "html_metadata": metadata,
                  "metadata_first": bool(tag and not warning), "recognized_text": text}
    else:
        result = score_ocr(case, raw)
    save(E / f"{slot}.score.json", result)
    print(json.dumps({k: v for k, v in result.items() if k != "recognized_text"}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=("freeze", "preflight", "send", "score"))
    parser.add_argument("slot", nargs="?")
    parser.add_argument("--recovery", action="store_true")
    args = parser.parse_args()
    if args.operation == "send":
        send(args.slot, recovery=args.recovery)
    elif args.operation == "score":
        score(args.slot)
    else:
        {"freeze": freeze, "preflight": preflight}[args.operation]()


if __name__ == "__main__":
    main()
