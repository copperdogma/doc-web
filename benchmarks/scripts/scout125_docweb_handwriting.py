"""Scout 125 public handwriting matrix and US$7.50 serial dispatch gate."""
from __future__ import annotations

import argparse
import base64
from decimal import Decimal, ROUND_CEILING
import fcntl
import io
import json
import os
from pathlib import Path
import sys
import time

import httpx
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from benchmarks.scripts import scout124_docweb as previous  # noqa: E402

E = ROOT / "docs/evals/evidence/102-minimax-m4"
RAW = ROOT / "output/fixtures/scout125-minimax-m4"
WALLET = E / "wallet.json"
MODEL = "minimax/minimax-m4-20261203"
ALIAS = "minimax/minimax-m4"
PROVIDER = "minimax"
CAP = 7_500_000_000
ROUTER_RESERVE = 973_707_264  # (1M × $0.80/M + 32,768 × $3.10/M) × 1.08
WILLS_SHA = "5ba0e3cde1eb6c09e275809a8410c7b5f5ee170f2088c60a6bf494ea331b6157"
ARMS = {"m4": MODEL, "hydrogen": previous.HYDROGEN, "flash": previous.FLASH}
RESERVE = {"m4": ROUTER_RESERVE, **{
    arm: previous.BOUNDS[model][-1] for arm, model in ARMS.items() if arm != "m4"
}}
CASES = ("barney", "alverson", "wills")
ROUTE = {"only": [PROVIDER], "order": [PROVIDER], "allow_fallbacks": False,
         "require_parameters": True, "max_price": {"prompt": 0.80, "completion": 3.10}}
load, save, secure, digest = previous.load, previous.save, previous.secure, previous.digest


def freeze(wills):
    if (E / "matrix.json").exists() or WALLET.exists():
        raise ValueError("refuse to overwrite a frozen run")
    if digest(wills.read_bytes()) != WILLS_SHA:
        raise ValueError("Wills image differs from owner-sealed source")
    RAW.mkdir(parents=True, exist_ok=True, mode=0o700)
    E.mkdir(parents=True, exist_ok=True)
    entries = {}
    original_matrix = load(previous.E / "matrix.json")["cases"]
    for case in CASES:
        source = case if case != "wills" else "barney"
        candidate = load(previous.OLD / f"ocr-{source}-candidate.json")
        flash = load(previous.OLD / f"ocr-{source}-control.json")
        inline = candidate["contents"][0]["parts"][1]["inlineData"]
        if case == "wills":
            inline.update(mimeType="image/jpeg", data=base64.b64encode(wills.read_bytes()).decode())
        flash["contents"][0]["parts"][1]["inlineData"] = inline
        if candidate["contents"] != flash["contents"] or candidate["systemInstruction"] != flash["systemInstruction"]:
            raise ValueError("controls disagree on the source or semantic prompt")
        source_bytes = base64.b64decode(inline["data"], altchars=b"-_", validate=True)
        source_hash = digest(source_bytes)
        if source_hash != original_matrix[f"ocr-{case}-glm"]["image_digest"]:
            raise ValueError("source differs from the frozen LOC matrix")
        m4 = previous.chat(candidate)
        m4["model"], m4["provider"] = MODEL, ROUTE
        with Image.open(io.BytesIO(source_bytes)) as decoded:
            dimensions = list(decoded.size)
        for arm, body in (("m4", m4), ("hydrogen", candidate), ("flash", flash)):
            slot = f"{case}-{arm}"
            request = previous.compact(body)
            path = RAW / f"{slot}.request.json"
            secure(path, request)
            sha = digest(request)
            if arm != "m4" and sha != original_matrix[f"ocr-{case}-{arm}"]["digest"]:
                raise ValueError("control request no longer matches maintained comparable config")
            entries[slot] = {"case": case, "arm": arm, "model": ARMS[arm],
                             "image": source_hash, "dimensions": dimensions,
                             "path": str(path.relative_to(ROOT)), "sha256": sha,
                             "reserve": RESERVE[arm]}
    producing_files = (Path(__file__), Path(previous.__file__),
                       ROOT / "benchmarks/scorers/handwritten_notes_transcription.py",
                       ROOT / "benchmarks/scripts/scout116_doc_web_score.py",
                       ROOT / "modules/extract/ocr_ai_gpt51_v1/main.py",
                       ROOT / "testdata/handwritten-notes-barney-real.txt",
                       ROOT / "testdata/handwritten-notes-alverson-real.txt",
                       previous.E / "wills-page-1-golden.txt", previous.E / "sources.json")
    planned = 4 * sum(RESERVE.values())
    if planned > CAP:
        raise ValueError("planned calls exceed owner ceiling")
    save(E / "matrix.json", {"slots": entries, "cap_nanousd": CAP, "planned_nanousd": planned,
                            "files": {str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in producing_files},
                            "concurrency": 1, "subject_output_cache": False, "judges": [],
                            "progression": list(CASES)})
    save(WALLET, {"cap_nanousd": CAP, "closed": False, "calls": []})


def request_for(row):
    raw = (ROOT / row["path"]).read_bytes()
    if digest(raw) != row["sha256"]:
        raise ValueError("request hash drift")
    return raw


def headers(arm):
    if arm == "m4":
        return {"Authorization": "Bearer " + os.environ["DOC_WEB_OPENROUTER_API_KEY"],
                "X-OpenRouter-Metadata": "enabled"}
    return previous.credentials(ARMS[arm])


def preflight():
    matrix = load(E / "matrix.json")
    result = {"controls": {}, "counts": {}}
    with httpx.Client(timeout=35, follow_redirects=False) as client:
        key = client.get(previous.OR + "key", headers=headers("m4"))
        endpoint_response = client.get(previous.OR + f"models/{MODEL}/endpoints", headers=headers("m4"))
        zdr = client.get(previous.OR + "endpoints/zdr", headers=headers("m4"))
        for r in (key, endpoint_response, zdr):
            r.raise_for_status()
        ep, = [e for e in endpoint_response.json()["data"]["endpoints"]
               if e["tag"] == PROVIDER and e["name"].endswith(MODEL)]
        price = ep["pricing"]
        if not (ep["context_length"] <= 1_000_000 and ep["max_completion_tokens"] >= 32768
                and Decimal(price["prompt"]) <= Decimal("0.0000008")
                and Decimal(price["completion"]) <= Decimal("0.0000031")
                and not any(Decimal(price.get(k, 0)) for k in ("request", "image", "input_cache_write"))
                and {"reasoning", "max_tokens"} <= set(ep["supported_parameters"])):
            raise ValueError("route price or transport exceeds fixed contract")
        result.update(key_status=key.status_code, endpoint_status=endpoint_response.status_code,
                      zdr_registry_status=zdr.status_code,
                      zdr_listed=any(r.get("tag") == PROVIDER and r.get("model_id") in (ALIAS, MODEL)
                                     for r in zdr.json()["data"]),
                      route={k: ep[k] for k in ("name", "tag", "context_length", "max_completion_tokens",
                                                "pricing", "supported_parameters")})
        for arm in ("hydrogen", "flash"):
            model = ARMS[arm]
            metadata = client.get(previous.GOOGLE + model, headers=headers(arm))
            data = metadata.json()
            methods = data.get("supportedGenerationMethods", [])
            result["controls"][arm] = {"status": metadata.status_code, "identity": data.get("name"),
                                        "methods": methods}
            if not (metadata.is_success and data.get("name") == f"models/{model}"
                    and "generateContent" in methods and "countTokens" in methods):
                continue
            for slot, row in matrix["slots"].items():
                if row["arm"] != arm:
                    continue
                count_response = client.post(previous.GOOGLE + model + ":countTokens", headers=headers(arm),
                     json={"generateContentRequest": {"model": f"models/{model}", **json.loads(request_for(row))}})
                count = count_response.json().get("totalTokens")
                result["counts"][slot] = {"status": count_response.status_code, "count": count,
                    "sha256": row["sha256"], "admitted": count_response.is_success and type(count) is int
                    and 0 < count <= previous.BOUNDS[model][0]}
    save(E / "preflight.json", result)
    print(json.dumps(result, indent=2))


def validate_router(body, receipt):
    models = (body.get("model"), receipt.get("model"))
    provider_names = (body.get("provider"), receipt.get("provider_name"))
    native_models = [receipt.get("upstream_model"), receipt.get("provider_model"), *[
        path.get("model_permaslug") for path in receipt.get("provider_responses", [])
        if isinstance(path, dict)]]
    if any(m not in {ALIAS, MODEL} for m in models) or (MODEL not in models and
            not any(isinstance(m, str) and m.lower().split("/")[-1] == MODEL.split("/")[-1]
                    for m in native_models)):
        raise ValueError("dated served identity not established")
    if not provider_names[1] or any(p and p.lower().replace(" ", "") != PROVIDER for p in provider_names):
        raise ValueError("returned provider differs from Minimax")
    choice, = body["choices"]
    if (receipt.get("id") != body.get("id") or receipt.get("cancelled") is True
            or receipt.get("finish_reason") != "stop" or choice.get("finish_reason") != "stop"
            or choice.get("error") or choice["message"].get("refusal")):
        raise ValueError("nonterminal or mismatched generation")
    tokens = receipt.get("native_tokens_prompt"), receipt.get("native_tokens_completion")
    if (any(type(t) is not int or t <= 0 for t in tokens)
            or tokens[0] > 1_000_000 or tokens[1] > 32768
            or not isinstance(body.get("usage"), dict)):
        raise ValueError("native usage not present or outside admitted bounds")
    text = choice["message"]["content"]
    if not isinstance(text, str) or not text.strip():
        raise ValueError("visible output missing")
    return text


def eligible_to_dispatch(row, proof):
    if proof.get("key_status") != 200 or proof.get("route", {}).get("tag") != PROVIDER:
        raise ValueError("authenticated M4 catalog preflight missing")
    if row["arm"] != "m4":
        count = proof["counts"].get(f"{row['case']}-{row['arm']}", {})
        if not count.get("admitted") or count.get("sha256") != row["sha256"]:
            raise ValueError("exact-input Google count admission missing")


def begin_event(ledger, row, slot, recovery):
    calls = ledger["calls"]
    arm = row["arm"]
    attempt = slot + ("-recovery" if recovery else "")
    if ledger["closed"] or any(r["state"] == "pending" for r in calls):
        raise ValueError("wallet closed or unresolved in-flight POST")
    if any(r["attempt"] == attempt for r in calls):
        raise ValueError("duplicate POST")
    if row["case"] != "barney":
        preceding = CASES[CASES.index(row["case"]) - 1]
        if not (E / f"{preceding}-source-gate-pass.json").is_file():
            raise ValueError("previous source review gate has not approved progression")
    if recovery:
        failed = next((r for r in calls if r["attempt"] == slot), {})
        if failed.get("state") != "recoverable" or any(r["arm"] == arm and r["attempt"].endswith("-recovery") for r in calls):
            raise ValueError("recovery requires a recognized operational fault and one slot per arm")
    used = sum(r["cost_nanousd"] if r["cost_nanousd"] is not None else r["reserve"] for r in calls)
    if used + row["reserve"] > min(CAP, ledger["cap_nanousd"]):
        raise ValueError("hard cap would be exceeded")
    event = {**{k: row[k] for k in ("arm", "model", "sha256", "reserve")}, "slot": slot,
             "attempt": attempt, "state": "pending", "cost_nanousd": None}
    calls.append(event)
    return event


def dispatch(slot, recovery):
    matrix = load(E / "matrix.json")
    if any(digest((ROOT / name).read_bytes()) != sha for name, sha in matrix["files"].items()):
        raise ValueError("frozen source, scorer or runner drift")
    row = matrix["slots"][slot]
    raw = request_for(row)
    eligible_to_dispatch(row, load(E / "preflight.json"))
    arm, model = row["arm"], row["model"]
    auth = headers(arm)
    with (RAW / "dispatch.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        ledger = load(WALLET)
        event = begin_event(ledger, row, slot, recovery)
        save(WALLET, ledger)
        base = RAW / event["attempt"]
        started = time.monotonic()
        try:
            with httpx.Client(timeout=httpx.Timeout(600, connect=25), follow_redirects=False) as client:
                response = client.post(previous.OR + "chat/completions" if arm == "m4" else
                    previous.GOOGLE + model + ":generateContent", content=raw,
                    headers={**auth, "Content-Type": "application/json"})
                event.update(http=response.status_code, latency_ms=round((time.monotonic()-started)*1000, 2))
                secure(base.with_suffix(".response.json"), response.content)
                event["response_sha256"] = digest(response.content)
                data = response.json()
                if arm == "m4" and data.get("id"):
                    receipt = previous.or_receipt(data, client, auth, base)
                    cost = receipt.get("total_cost")
                    if type(cost) in (int, float) and cost >= 0:
                        event["cost_nanousd"] = int((Decimal(str(cost)) * Decimal("1.08") * 10**9)
                                                   .to_integral_value(rounding=ROUND_CEILING))
                    event["subject_cost_usd"] = receipt.get("total_cost")
                    event["served"] = {"chat": data.get("model"), "generation": receipt.get("model"),
                                       "provider": receipt.get("provider_name"),
                                       "upstream": receipt.get("upstream_model"),
                                       "provider_responses": [{k: p[k] for k in ("model_permaslug", "provider_name") if k in p}
                                           for p in receipt.get("provider_responses", []) if isinstance(p, dict)]}
                    event["usage"] = data.get("usage")
                    event["native_usage"] = {k: receipt.get(k) for k in
                                             ("native_tokens_prompt", "native_tokens_completion", "native_tokens_reasoning")}
                    text = validate_router(data, receipt)
                elif arm != "m4" and data.get("usageMetadata"):
                    event["cost_nanousd"] = previous.google_charge(model, data)
                    event["subject_cost_usd"] = event["cost_nanousd"] / 1e9 if event["cost_nanousd"] is not None else None
                    event["served"] = data.get("modelVersion")
                    event["usage"] = data.get("usageMetadata")
                    text = previous.validate_google(model, data, json.loads(raw))
                else:
                    error = data.get("error", {})
                    event["error_code"] = error.get("code")
                    if response.status_code in (429, 500, 502, 503, 504):
                        event["state"] = "recoverable"
                    if (arm == "m4" and response.status_code in (400, 401, 402, 403, 404, 422, 429, 503)
                            and not error.get("metadata", {}).get("provider_name")):
                        event["cost_nanousd"] = 0
                    raise ValueError("no billable response envelope")
            if event["cost_nanousd"] is None or event["cost_nanousd"] > row["reserve"]:
                ledger["closed"] = True
                raise ValueError("settled charge exceeds admitted exposure or cannot reconcile")
            secure(base.with_suffix(".answer.txt"), text.encode())
            event["state"] = "eligible"
        except (ValueError, httpx.HTTPError, KeyError, TypeError) as exc:
            if isinstance(exc, (httpx.ConnectError, httpx.TimeoutException)):
                event["state"] = "recoverable"
            if event["state"] == "pending":
                event["state"] = "blocked"
            # Raw errors stay in protected storage; error body content does not enter the ledger.
            event["classification"] = type(exc).__name__
            secure(base.with_suffix(".failure.txt"), str(exc).encode())
        finally:
            save(WALLET, ledger)
    print(json.dumps(event))


def score(slot):
    event = next(r for r in reversed(load(WALLET)["calls"]) if r["slot"] == slot)
    if event["state"] != "eligible":
        raise ValueError("response failed valid-score admission")
    raw = (RAW / (event["attempt"] + ".answer.txt")).read_text()
    case = slot.split("-")[0]
    if case == "wills":
        clean, metadata, tag, warning = previous._extract_ocr_metadata(raw)
        text = previous.htr.html_to_text(previous.sanitize_html(clean))
        result = {**previous.htr.score_text_pair((previous.E / "wills-page-1-golden.txt").read_text(), text),
                  "html_metadata": metadata, "metadata_first": bool(tag and not warning), "recognized_text": text}
    else:
        result = previous.score_ocr(case, raw)
    save(E / f"{slot}.score.json", result)
    print(json.dumps({k: v for k, v in result.items() if k != "recognized_text"}))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=("freeze", "preflight", "dispatch", "score"))
    parser.add_argument("argument", nargs="?")
    parser.add_argument("--recovery", action="store_true")
    args = parser.parse_args()
    if args.operation == "freeze":
        freeze(Path(args.argument))
    elif args.operation == "preflight":
        preflight()
    elif args.operation == "dispatch":
        dispatch(args.argument, args.recovery)
    else:
        score(args.argument)


if __name__ == "__main__":
    main()
