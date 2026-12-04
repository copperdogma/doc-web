"""Verify the Scout 125 handwriting matrix, receipts and scores without network."""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
from pathlib import Path
import socket
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from benchmarks.scripts import scout125_docweb_handwriting as run  # noqa: E402


def require(condition, message):
    if not condition:
        raise ValueError(message)


def forbid(*args, **kwargs):
    raise RuntimeError("Scout 125 verification forbids network")


def response_path(event, extension):
    return (run.RAW / event["attempt"]).with_suffix(extension)


def verify():
    matrix = run.load(run.E / "matrix.json")
    wallet = run.load(run.WALLET)
    preflight = run.load(run.E / "preflight.json")
    require(matrix["cap_nanousd"] == wallet["cap_nanousd"] == run.CAP, "changed cap")
    require(matrix["planned_nanousd"] == 4 * sum(run.RESERVE.values()) <= run.CAP, "unsafe planned exposure")
    require(wallet["closed"], "wallet is open")
    require(preflight["key_status"] == 200 and preflight["route"]["tag"] == run.PROVIDER
            and preflight["zdr_listed"] is False, "incorrect route evidence")
    for relative, sha in matrix["files"].items():
        require(run.digest((ROOT / relative).read_bytes()) == sha, "changed producing source")
    for case in run.CASES:
        images = set()
        prompts = set()
        for arm in run.ARMS:
            row = matrix["slots"][f"{case}-{arm}"]
            request = json.loads(run.request_for(row))
            if arm == "m4":
                system, user = request["messages"]
                text, image = user["content"]
                prompt = system["content"], text["text"]
                payload = image["image_url"]["url"].split(",", 1)[1]
                require(request["provider"] == run.ROUTE and request["model"] == run.MODEL
                        and request["reasoning"] == {"effort": "high"} and request["max_tokens"] == 32768
                        and "response_format" not in request, "M4 wire mismatch")
            else:
                text, image = request["contents"][0]["parts"]
                prompt = request["systemInstruction"]["parts"][0]["text"], text["text"]
                payload = image["inlineData"]["data"]
            source = base64.b64decode(payload, altchars=b"-_", validate=True)
            require(run.digest(source) == row["image"], "source bytes differ from plan")
            images.add(row["image"])
            prompts.add(prompt)
        require(len(images) == len(prompts) == 1, "fresh arms used different image or prompt")
    exposures = {"settled_nanousd": 0, "unresolved_reserve_nanousd": 0}
    summary = []
    for event in wallet["calls"]:
        row = matrix["slots"][event["slot"]]
        for k in ("arm", "model", "sha256", "reserve"):
            require(event[k] == row[k], "ledger differs from frozen admission")
        cost = event["cost_nanousd"]
        if cost is None:
            exposures["unresolved_reserve_nanousd"] += event["reserve"]
        else:
            require(0 <= cost <= event["reserve"], "call exceeded admission")
            exposures["settled_nanousd"] += cost
        require(sum(exposures.values()) <= run.CAP, "hard cap exceeded")
        if event.get("response_sha256"):
            require(run.digest(response_path(event, ".response.json").read_bytes()) == event["response_sha256"],
                    "protected response hash mismatch")
        if event["state"] != "eligible":
            continue
        response = run.load(response_path(event, ".response.json"))
        if event["arm"] == "m4":
            receipt = run.load(response_path(event, ".generation.json"))["data"]
            raw = run.validate_router(response, receipt)
            require(receipt.get("num_media_prompt") == 1 and not receipt.get("response_cache_source_id"),
                    "candidate original image intake or uncached output unverified")
            require(receipt.get("total_cost") == event["subject_cost_usd"], "Router billed cost mismatch")
        else:
            raw = run.previous.validate_google(event["model"], response, json.loads(run.request_for(row)))
            require(run.previous.google_charge(event["model"], response) == cost, "Google rated usage mismatch")
        require(raw == response_path(event, ".answer.txt").read_text(), "stored visible answer mismatch")
        score = run.load(run.E / f"{event['slot']}.score.json")
        if row["case"] == "wills":
            clean, meta, tag, warning = run.previous._extract_ocr_metadata(raw)
            text = run.previous.htr.html_to_text(run.previous.sanitize_html(clean))
            gold = (run.previous.E / "wills-page-1-golden.txt").read_text()
            computed = {**run.previous.htr.score_text_pair(gold, text), "html_metadata": meta,
                        "metadata_first": bool(tag and not warning), "recognized_text": text}
        else:
            computed = run.previous.score_ocr(row["case"], raw)
        require(computed == score, "maintained score mismatch")
        summary.append({"slot": event["slot"], "ratio": computed["ratio"],
                        "metadata_first": computed["metadata_first"], "latency_ms": event["latency_ms"],
                        "subject_cost_usd": event["subject_cost_usd"]})
    return {**exposures, "cap_nanousd": run.CAP, "paid_or_attempted_posts": len(wallet["calls"]), "scores": summary}


def protected_artifacts():
    artifacts = {}
    for path in sorted(run.RAW.iterdir()):
        if not path.is_file() or path.name == "dispatch.lock":
            continue
        with path.open("rb") as stream:
            artifacts[str(path.relative_to(ROOT))] = {
                "sha256": hashlib.file_digest(stream, "sha256").hexdigest(),
                "size": path.stat().st_size,
            }
    return artifacts


def capture_manifest(artifacts):
    return {
        "base": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "branch": subprocess.check_output(["git", "branch", "--show-current"], cwd=ROOT, text=True).strip(),
        "worktree": str(ROOT),
        "protected_artifacts": artifacts,
        "verifier": "python benchmarks/scripts/verify_scout125_docweb_handwriting.py",
    }


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--seal", action="store_true")
    args = cli.parse_args()
    socket.socket.connect = socket.socket.connect_ex = socket.create_connection = forbid
    result, artifacts = verify(), protected_artifacts()
    manifest_path = run.E / "manifest.json"
    verification_path = run.E / "verification.json"
    if args.seal:
        require(not manifest_path.exists() and not verification_path.exists(),
                "sealed evidence already exists")
        run.save(manifest_path, capture_manifest(artifacts))
        run.save(verification_path, result)
    else:
        sealed = run.load(manifest_path)
        # The base and branch describe the run even after its evidence lands.
        ancestry = subprocess.run(["git", "merge-base", "--is-ancestor", sealed["base"], "HEAD"],
                                  cwd=ROOT, capture_output=True, check=False)
        require(ancestry.returncode == 0, "recorded producing base is missing from Git ancestry")
        require(sealed["protected_artifacts"] == artifacts, "protected artifacts drifted")
        require(run.load(verification_path) == result, "verification differs from sealed result")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
