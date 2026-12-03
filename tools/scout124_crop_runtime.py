"""Exercise the real assisted crop driver with Scout124 receipts at its vision seam."""
from __future__ import annotations

import json
import os
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from benchmarks.scripts import hydrogen_runtime_transport  # noqa: E402
from benchmarks.scripts import scout124_docweb as owner  # noqa: E402
from tools import neon_detector_099_runtime as former  # noqa: E402

prior = former.prior
prior.FIXTURE = owner.RAW / "runtime"
prior.LAYOUT_CACHE = prior.FIXTURE / "paddle-cache"


def prepare():
    prior.prepare_driver()
    registry_path = prior.FIXTURE / "registry.yaml"
    registry = yaml.safe_load(registry_path.read_text())
    registry["modules"]["crop_illustrations_guided_v1"]["entrypoint"] = str(Path(__file__).relative_to(ROOT))
    registry_path.write_text(yaml.safe_dump(registry))
    projected = prior.FIXTURE / "guided_with_meta_provenance.py"
    old = f'"Google" if rescue_model == "{former.owner.NEON}"'
    text = projected.read_text()
    if text.count(old) != 1:
        raise ValueError("generated provider provenance seam changed")
    text = text.replace(old, f'"OpenRouter PrimeIntellect [{owner.MODEL}]" if rescue_model == "{former.owner.NEON}"')
    detector_model_field = 'px["_detector_model"] = rescue_model'
    if text.count(detector_model_field) != 1:
        raise ValueError("generated detector model provenance seam changed")
    canonical_field = f'px["_detector_model"] = "{owner.MODEL}" if rescue_model == "{former.owner.NEON}" else rescue_model'
    projected.write_text(text.replace(detector_model_field, canonical_field))


def replay(slot, arm, url, raw):
    body = json.loads(raw)
    if "-caption-" in slot:
        slot = slot.replace("-candidate-", "-control-")
        body["generationConfig"]["maxOutputTokens"] = 8192
    matrix = owner.load(owner.E / "matrix.json")
    row, frozen = owner.body_for(matrix, slot)
    is_subject = row["model"] == owner.MODEL
    expected = owner.chat(body, schema=True) if is_subject else body
    if json.loads(frozen) != expected:
        raise ValueError(f"real assisted caller drift from frozen request: {slot}")
    calls = owner.load(owner.E / "wallet-crop.json")["calls"]
    event = next((r for r in reversed(calls) if r["slot"] == slot), None)
    if event is None and "-caption-" in slot:
        # The first runtime to request this exact caption performs its single
        # guarded dispatch. The second must bind the same count and bytes.
        event = owner.send(slot)
    if event is None or event["state"] != "eligible":
        raise ValueError(f"missing fully admitted runtime receipt: {slot}")
    base = owner.RAW / event["attempt"]
    stored = base.with_suffix(".response.json").read_bytes()
    if owner.digest(stored) != event["response_sha256"]:
        raise ValueError("provider response identity changed")
    if not is_subject:
        return stored
    raw_response = json.loads(stored)
    answer = base.with_suffix(".answer.txt").read_text()
    usage = raw_response["usage"]
    # Preserve the legacy strict detector adapter shape after validating real
    # Router identity, schema, usage and raw custody in the guarded sender.
    return owner.compact({"modelVersion": former.owner.NEON, "responseId": raw_response["id"],
        "candidates": [{"finishReason": "STOP", "content": {"role": "model", "parts": [{"text": answer}]}}],
        "usageMetadata": {"promptTokenCount": usage["prompt_tokens"],
                          "candidatesTokenCount": usage["completion_tokens"]}})


if __name__ == "__main__":
    arguments = sys.argv[1:]
    if arguments == ["prepare"]:
        prepare()
    elif len(arguments) == 4 and arguments[0] == "driver":
        prior.driver(arguments[1], arguments[2], arguments[3])
    elif "--ocr-manifest" in arguments:
        former.configure_emitter()
        hydrogen_runtime_transport.send_runtime = replay
        if os.environ.get("HYDROGEN_094_RUNTIME_ARM") not in prior.MODELS:
            raise ValueError("invalid assisted role")
        prior.stage()
    else:
        raise SystemExit("expected prepare or driver <candidate|control> <run id> <page>")
