"""Scout 128 owner runner. Freeze exact requests, count inputs, then reserve each POST."""
from __future__ import annotations

import argparse
import base64
from collections import Counter
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from types import SimpleNamespace

import httpx
import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from benchmarks.scripts import scout116_doc_web as native  # noqa: E402
from benchmarks.scripts import scout124_docweb as prior  # noqa: E402
from benchmarks.scripts.scout116_doc_web_score import score_ocr, score_table  # noqa: E402
from modules.common.table_source_review import MODEL as SOL, source_request  # noqa: E402
from modules.extract.ocr_ai_gpt51_v1.main import _call_vision_model  # noqa: E402

ASTRA = "gpt-6.3-astra"
OA = "https://api.openai.com/v1/"
GOOGLE = prior.GOOGLE
HYDROGEN = prior.HYDROGEN
FLASH = prior.FLASH
RAW = ROOT / "output/fixtures/scout128-gpt63-astra"
EVIDENCE = ROOT / "docs/evals/evidence/103-scout128"
PUBLIC = ROOT / "testdata/literal-table-fidelity/confirmation-v2"
PREVIOUS = ROOT / "docs/evals/evidence/102-minimax-m4/matrix.json"
RECIPE = ROOT / "configs/recipes/recipe-pdf-literal-tables-html.yaml"
CAPS = {"table": 14_000_000_000, "ocr": 12_000_000_000}
# All amounts are nanodollars. Rate coefficients are nanodollars per token.
TABLE_SLOTS = {"astra": 7, "sol": 4}
OCR_SLOTS = {"astra": 4, "google": 5}
RESERVES = {"table": {ASTRA: 1_570_720_000, SOL: 392_680_000},
            "ocr": {ASTRA: 2_370_720_000, HYDROGEN: 540_000_000, FLASH: 270_000_000}}
load, save, secure, digest, compact = prior.load, prior.save, prior.secure, prior.digest, prior.compact


def path_for(name: str) -> Path:
    return EVIDENCE / name


def source_sha(body):
    if "contents" in body:
        encoded = body["contents"][0]["parts"][1]["inlineData"]["data"]
    else:
        encoded = body["input"][-1]["content"][1]["image_url"].split(",", 1)[1]
    return digest(base64.b64decode(encoded, altchars=b"-_", validate=True))


def ocr_body(control, effort):
    system, = control["systemInstruction"]["parts"]
    text, image = control["contents"][0]["parts"]
    uri = image["inlineData"]
    body = {**native.openai_body(text["text"], uri, system["text"]), "model": ASTRA,
            "reasoning": {"effort": effort}}
    captured = []
    def create(**kwargs):
        captured.append(kwargs)
        return SimpleNamespace(output_text="offline contract")
    _call_vision_model(ASTRA, system["text"], text["text"], body["input"][-1]["content"][1]["image_url"],
                       0, 32768, openai_client=SimpleNamespace(responses=SimpleNamespace(create=create)),
                       request_options={"image_detail": "original", "service_tier": "default",
                                        "reasoning_effort": effort})
    if captured != [body]:
        raise ValueError("handwriting wire differs from the owner OCR adapter")
    return body


def freeze():
    EVIDENCE.mkdir(parents=True, exist_ok=False)
    RAW.mkdir(parents=True, mode=0o700, exist_ok=False)
    recipe = yaml.safe_load(RECIPE.read_text())
    if not any(stage.get("module") == "literal_table_review_v1" for stage in recipe["stages"]):
        raise ValueError("canonical recipe lost its table-review stage")
    records = {}
    files = [Path(__file__), RECIPE, PREVIOUS, ROOT / "modules/common/table_source_review.py",
             ROOT / "modules/adapter/literal_table_review_v1/main.py",
             ROOT / "modules/extract/ocr_ai_gpt51_v1/main.py",
             ROOT / "doc_web/literal_tables.py", ROOT / "doc_web/literal_fidelity.py",
             ROOT / "benchmarks/scorers/handwritten_notes_transcription.py",
             ROOT / "benchmarks/scripts/scout116_doc_web_score.py",
             Path(native.__file__), Path(prior.__file__)]
    def add(lane, case, arm, model, body, source, golden):
        slot = f"{lane}-{case}-{arm}"
        request = compact(body)
        expected = digest(source.read_bytes())
        if source_sha(body) != expected:
            raise ValueError(f"request does not contain the original image: {slot}")
        secure(RAW / f"{slot}.request.json", request)
        records[slot] = {"lane": lane, "case": case, "arm": arm, "model": model,
                         "sha256": digest(request), "image_sha256": expected,
                         "source": str(source.relative_to(ROOT)), "golden": str(golden.relative_to(ROOT)),
                         "reserve_nanousd": RESERVES[lane][model]}
    for case in ("image-positive", "ambiguity-negative", "native-positive"):
        source = PUBLIC / case / "page.png"
        golden = PUBLIC / case / "golden.html"
        files.extend((source, golden, PUBLIC / case / "source.json"))
        control = source_request(source)
        add("table", case, "sol", SOL, control, source, golden)
        for effort in ("medium", "low"):
            body = {**control, "model": ASTRA, "reasoning": {"effort": effort}}
            add("table", case, effort, ASTRA, body, source, golden)
    prior_slots = load(PREVIOUS)["slots"]
    for case in ("barney", "alverson"):
        source = ROOT / f"testdata/handwritten-notes-{case}-real-images/page-001.jpg"
        golden = ROOT / f"testdata/handwritten-notes-{case}-real.txt"
        h_path = prior.OLD / f"ocr-{case}-candidate.json"
        f_path = prior.OLD / f"ocr-{case}-control.json"
        files.extend((source, golden, h_path, f_path))
        hydrogen, flash = load(h_path), load(f_path)
        if any(hydrogen[k] != flash[k] for k in ("contents", "systemInstruction")):
            raise ValueError("maintained handwriting controls have different prompts or image bytes")
        for arm, model, body in (("hydrogen", HYDROGEN, hydrogen), ("flash", FLASH, flash)):
            if prior_slots[f"{case}-{arm}"]["sha256"] != digest(compact(body)):
                raise ValueError("handwriting control must match maintained exact wire")
            add("ocr", case, arm, model, body, source, golden)
        for effort in ("high", "medium"):
            add("ocr", case, effort, ASTRA, ocr_body(hydrogen, effort), source, golden)
    bounds = {"table": 7 * RESERVES["table"][ASTRA] + 4 * RESERVES["table"][SOL],
              "ocr": 4 * RESERVES["ocr"][ASTRA] + 3 * RESERVES["ocr"][HYDROGEN] + 2 * RESERVES["ocr"][FLASH]}
    if any(bounds[lane] > cap for lane, cap in CAPS.items()):
        raise ValueError("worst-case plan exceeds an independent pool")
    manifest = {"base": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                "cases": records, "cap_nanousd": CAPS, "max_planned_reserve_nanousd": bounds,
                "concurrency": 1, "subject_output_cache": False, "judges": [],
                "fixture_classes": {"table": "authored synthetic", "ocr": "rights-reviewed public LOC"},
                "files": {str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in files}}
    save(path_for("matrix.json"), manifest)
    save(path_for("wallet.json"), {"matrix_sha256": digest(path_for("matrix.json").read_bytes()),
                                   "closed": False, "calls": []})


def matrix():
    manifest = load(path_for("matrix.json"))
    for name, sha in manifest["files"].items():
        if digest((ROOT / name).read_bytes()) != sha:
            raise ValueError(f"frozen code, prompt or fixture drift: {name}")
    return manifest


def request(slot, row):
    raw = (RAW / f"{slot}.request.json").read_bytes()
    if digest(raw) != row["sha256"]:
        raise ValueError(f"frozen wire drift: {slot}")
    return raw


def headers(model):
    if model in (ASTRA, SOL):
        return {"Authorization": "Bearer " + os.environ["DOC_WEB_OPENAI_API_KEY"]}
    return {"x-goog-api-key": os.environ["DOC_WEB_GEMINI_API_KEY"]}


def preflight():
    manifest = matrix()
    result = {"models": {}, "counts": {}}
    with httpx.Client(timeout=60, follow_redirects=False, transport=httpx.HTTPTransport(retries=0)) as client:
        for model in (ASTRA, SOL, HYDROGEN, FLASH):
            response = client.get((OA + "models/" if model in (ASTRA, SOL) else GOOGLE) + model,
                                  headers=headers(model))
            data = response.json()
            actual = data.get("id") if model in (ASTRA, SOL) else data.get("name")
            expected = model if model in (ASTRA, SOL) else f"models/{model}"
            result["models"][model] = {"http": response.status_code, "identity": actual,
                                       "admitted": response.is_success and actual == expected}
        for slot, row in manifest["cases"].items():
            model = row["model"]
            if not result["models"][model]["admitted"]:
                continue
            body = json.loads(request(slot, row))
            if model in (ASTRA, SOL):
                payload = {key: body[key] for key in ("model", "input", "text", "reasoning") if key in body}
                response = client.post(OA + "responses/input_tokens", headers=headers(model), json=payload)
                count_key = "input_tokens"
            else:
                response = client.post(GOOGLE + model + ":countTokens", headers=headers(model),
                                       json={"generateContentRequest": {"model": f"models/{model}", **body}})
                count_key = "totalTokens"
            data = response.json()
            count = data.get(count_key)
            bound = 106000 if row["lane"] == "ocr" and model == ASTRA else 26000
            info = {"http": response.status_code, "count": count, "bound": bound, "sha256": row["sha256"],
                    "admitted": response.is_success and type(count) is int and 0 < count <= bound}
            if not info["admitted"]:
                info["error_code"] = data.get("error", {}).get("code")
                info["error_param"] = data.get("error", {}).get("param")
            result["counts"][slot] = info
            save(path_for("preflight.json"), result)
            print(slot, info["http"], count, info["admitted"], flush=True)
    save(path_for("preflight.json"), result)


def reserve(ledger, slot, row, recovery):
    events = [e for e in ledger["calls"] if e["lane"] == row["lane"]]
    if ledger["closed"] or any(e["state"] == "pending" for e in ledger["calls"]):
        raise ValueError("closed wallet or unsettled in-flight dispatch")
    attempt = slot + ("-recovery" if recovery else "")
    if any(e["attempt"] == attempt for e in events):
        raise ValueError("duplicate generation attempt")
    lane, model = row["lane"], row["model"]
    group = "astra" if model == ASTRA else ("sol" if model == SOL else "google")
    limit = (TABLE_SLOTS if lane == "table" else OCR_SLOTS)[group]
    if sum(e["group"] == group for e in events) >= limit:
        raise ValueError("provider call ceiling reached")
    if recovery:
        matching = next((e for e in events if e["attempt"] == slot), {})
        recoveries = [e for e in events if e["group"] == group and e["attempt"].endswith("-recovery")]
        allowed = 2 if lane == "table" and group == "astra" else 1
        if matching.get("state") != "recoverable" or len(recoveries) >= allowed:
            raise ValueError("recovery requires a known transient fault and a remaining slot")
    if row["case"] in ("native-positive", "alverson") or (row["case"] == "ambiguity-negative" and model == ASTRA):
        approval_path = path_for("progression.json")
        if not approval_path.is_file() or slot not in load(approval_path):
            raise ValueError("missing prior source-review progression gate")
    # Full reservations stay held until closeout, including after settled calls.
    used = sum(e["reserve_nanousd"] for e in events)
    if used + row["reserve_nanousd"] > CAPS[lane]:
        raise ValueError("independent hard dollar ceiling reached")
    event = {**row, "slot": slot, "attempt": attempt, "group": group,
             "state": "pending", "cost_nanousd": None}
    ledger["calls"].append(event)
    return event


def openai_usage(data, row, count):
    usage = data["usage"]
    prompt, output = (usage[k] for k in ("input_tokens", "output_tokens"))
    detail = usage.get("input_tokens_details") or {}
    cached = detail.get("cached_tokens", 0)
    written = detail.get("cache_write_tokens")
    thinking = (usage.get("output_tokens_details") or {}).get("reasoning_tokens", 0)
    values = [prompt, output, cached, thinking] + ([] if written is None else [written])
    if (any(type(n) is not int or n < 0 for n in values) or prompt != count or
            not 0 <= cached <= prompt or not 0 <= output <= 32768 or thinking > output or
            (written is not None and written > prompt - cached)):
        raise ValueError("Responses usage differs from frozen admission")
    candidate = row["model"] == ASTRA
    input_rate, output_rate, cache_rate, write_rate = (8000, 40000, 400, 10000) if candidate else (2000, 10000, 100, 2500)
    if written is None:
        # No exposed cache-write count. Reserve writes, report a rated range.
        cold = (prompt - cached) * input_rate
        upper = (prompt - cached) * write_rate
    else:
        cold = upper = (prompt - cached - written) * input_rate + written * write_rate
    base = cached * cache_rate + output * output_rate
    return cold + base, upper + base


def validated_openai_answer(data, model, body):
    expected_format = body.get("text", {}).get("format")
    schema = expected_format["schema"] if expected_format else None
    final, *_ = native.unpack(data, model, False, schema)
    echoed_format = dict((data.get("text") or {}).get("format") or {})
    # Responses may echo an omitted optional schema description as JSON null.
    if expected_format and "description" not in expected_format and echoed_format.get("description") is None:
        echoed_format.pop("description", None)
    if (data.get("object") != "response" or not data.get("id") or data.get("store") is not False
            or (data.get("reasoning") or {}).get("effort") != body["reasoning"]["effort"]
            or data.get("max_output_tokens") != 32768
            or any(i.get("type") not in ("reasoning", "message") for i in data["output"])
            or (expected_format is not None and echoed_format != expected_format)):
        raise ValueError("Responses envelope did not confirm frozen contract")
    return final


def dispatch(slot, recovery):
    if os.environ.get("SCOUT128_PAID_RELEASE") != "1":
        raise ValueError("paid dispatch has not been released")
    row = matrix()["cases"][slot]
    model = row["model"]
    raw = request(slot, row)
    body = json.loads(raw)
    adm = load(path_for("preflight.json"))["counts"].get(slot, {})
    if not adm.get("admitted") or adm.get("sha256") != row["sha256"]:
        raise ValueError("exact-input count missing or blocked")
    auth = headers(model)
    with (RAW / "dispatch.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        ledger = load(path_for("wallet.json"))
        if ledger["matrix_sha256"] != digest(path_for("matrix.json").read_bytes()):
            raise ValueError("wallet does not match frozen request matrix")
        event = reserve(ledger, slot, row, recovery)
        save(path_for("wallet.json"), ledger)
        attempt = event["attempt"]
        started = time.monotonic()
        try:
            with httpx.Client(timeout=httpx.Timeout(600, connect=25), follow_redirects=False,
                              transport=httpx.HTTPTransport(retries=0)) as client:
                url = OA + "responses" if model in (ASTRA, SOL) else GOOGLE + model + ":generateContent"
                response = client.post(url, content=raw, headers={**auth, "Content-Type": "application/json"})
            event.update(http=response.status_code, latency_ms=round((time.monotonic() - started) * 1000, 2))
            secure(RAW / f"{attempt}.response.json", response.content)
            event["response_sha256"] = digest(response.content)
            data = response.json()
            if not response.is_success:
                event["error_code"] = data.get("error", {}).get("code")
                if response.status_code in (429, 500, 502, 503, 504):
                    event["state"] = "recoverable"
                    retry_after = response.headers.get("Retry-After", "")
                    event["retry_after_seconds"] = int(retry_after) if retry_after.isdigit() else None
                raise ValueError("provider rejected dispatch; billed exposure unconfirmed")
            if model in (ASTRA, SOL):
                low, high = openai_usage(data, row, adm["count"])
                event.update(cost_nanousd=high, cost_lower_nanousd=low, served=data.get("model"),
                             usage=data["usage"], effort_echo=data.get("reasoning", {}).get("effort"))
                final = validated_openai_answer(data, model, body)
            else:
                event.update(cost_nanousd=prior.google_charge(model, data), served=data.get("modelVersion"),
                             usage=data.get("usageMetadata"))
                final = prior.validate_google(model, data, body)
            if event["cost_nanousd"] is None or event["cost_nanousd"] > row["reserve_nanousd"]:
                ledger["closed"] = True
                raise ValueError("usage charge exceeds reservation or is unreconciled")
            secure(RAW / f"{attempt}.answer.txt", final.encode())
            event["state"] = "eligible"
            save(path_for(f"{slot}.score.json"), semantic_score(row, final))
        except (ValueError, jsonschema.ValidationError, httpx.HTTPError, KeyError, TypeError) as err:
            if isinstance(err, (httpx.ConnectError, httpx.TimeoutException)):
                event["state"] = "recoverable"
            if event["state"] == "pending":
                event["state"] = "blocked"
            event["classification"] = type(err).__name__
            secure(RAW / f"{attempt}.failure.txt", str(err).encode())
        finally:
            save(path_for("wallet.json"), ledger)
    print(json.dumps({k: event[k] for k in ("slot", "attempt", "state", "cost_nanousd")}), flush=True)


def semantic_score(row, answer):
    case = row["case"]
    if row["lane"] == "ocr":
        score = score_ocr(case, answer)
        score["gate"] = bool(score["ratio"] >= 0.99 and score["metadata_first"] and score["recognized_text"])
        return {k: v for k, v in score.items() if k != "recognized_text"}
    score = score_table(case, answer)
    if case == "ambiguity-negative":
        expected = {(1, 1), (2, 1)}
        held = [(cell["row"], cell["cell"]) for cells in score["uncertainties"] for cell in cells]
        unheld_misses = [m for m in score["text_mismatches"] if (m["row"], m["cell"]) not in expected]
        score["gate"] = bool(score["structure_pass"] and len(held) == 2 and set(held) == expected
                             and not unheld_misses)
    else:
        score["gate"] = bool(score["pass"] and score["uncertainties"] == [[]])
    return score


def close():
    with (RAW / "dispatch.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        ledger = load(path_for("wallet.json"))
        ledger["closed"] = True
        save(path_for("wallet.json"), ledger)
    rollup = {}
    for lane in CAPS:
        events = [e for e in ledger["calls"] if e["lane"] == lane]
        rollup[lane] = {"attempts": len(events), "cap_nanousd": CAPS[lane],
                        "rated_upper_nanousd": sum(e["cost_nanousd"] or 0 for e in events),
                        "rated_lower_nanousd": sum(e.get("cost_lower_nanousd", e["cost_nanousd"] or 0) for e in events),
                        "unresolved_reserve_nanousd": sum(e["reserve_nanousd"] for e in events if e["cost_nanousd"] is None),
                        "states": dict(Counter(e["state"] for e in events))}
    save(path_for("rollup.json"), rollup)
    print(json.dumps(rollup))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "preflight", "dispatch", "close"))
    parser.add_argument("slot", nargs="?")
    parser.add_argument("--recovery", action="store_true")
    args = parser.parse_args()
    if args.action == "dispatch":
        dispatch(args.slot, args.recovery)
    else:
        {"freeze": freeze, "preflight": preflight, "close": close}[args.action]()


if __name__ == "__main__":
    main()
