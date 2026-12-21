"""Freeze validation requests offline. No credentials, network, or paid dispatch."""

import base64
import json
from pathlib import Path

from benchmarks.scripts.table_sft import BASE, MODEL, ROOT, compact, digest, verify
from modules.common.table_source_review import (
    INPUT_LIMIT,
    OUTPUT_LIMIT,
    RESERVE_USD,
    source_request,
)

EVIDENCE = Path("docs/evals/evidence/109-table-specialization")
ORDER = (101, 105, 111, 115)  # one clear and one obscured page per layout
SOL = round(RESERVE_USD * 1_000_000)
GEMINI = (INPUT_LIMIT * 3 + 9) // 10 + (OUTPUT_LIMIT * 25 + 9) // 10
CAP = 2_500_000


def admit(spent, unresolved=0):
    """Amounts in micro-USD. No overlapping pairs or unknown charges."""
    return (
        type(spent) is int
        and spent >= 0
        and unresolved == 0
        and spent + SOL + GEMINI <= CAP
    )


def requests(path):
    sol = source_request(path)
    system, user = sol["input"]
    dimensions, image = user["content"]
    data = image["image_url"].split(",", 1)[1]
    if base64.b64decode(data, validate=True) != path.read_bytes():
        raise ValueError("unexpected source pixels")
    gemini = {
        "systemInstruction": {"parts": [{"text": system["content"][0]["text"]}]},
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": dimensions["text"]},
                    {
                        "inlineData": {"mimeType": "image/png", "data": data},
                        "mediaResolution": {"level": "MEDIA_RESOLUTION_HIGH"},
                    },
                ],
            }
        ],
        "generationConfig": {
            "thinkingConfig": {"thinkingLevel": "MINIMAL"},
            "maxOutputTokens": OUTPUT_LIMIT,
            "responseMimeType": "application/json",
            "responseJsonSchema": sol["text"]["format"]["schema"],
        },
    }
    return {BASE: gemini, MODEL: sol}


def freeze():
    if verify(ROOT) != json.loads((EVIDENCE / "summary.json").read_text()):
        raise ValueError("pilot changed")
    rows = {
        int(Path(m["image"]).stem): m
        for m in json.loads((ROOT / "manifest.json").read_text())
        if m["split"] == "validation"
    }
    if set(rows) != set(range(101, 121)) or not admit(3 * (SOL + GEMINI)):
        raise ValueError("invalid opening plan")
    plan = []
    for n in [*ORDER, *sorted(set(rows) - set(ORDER))]:
        row = rows[n]
        bodies = requests(ROOT / row["image"])
        plan.append(
            {
                "image": row["image"],
                "sha256": row["sha256"],
                "request_hashes": {
                    arm: digest(compact(body).encode()) for arm, body in bodies.items()
                },
            }
        )
    return {
        "status": "offline_only",
        "opening_pairs": len(ORDER),
        "validation_cap_micro_usd": CAP,
        "pair_reserve_micro_usd": SOL + GEMINI,
        "opening_reserve_micro_usd": len(ORDER) * (SOL + GEMINI),
        "requests": plan,
    }


if __name__ == "__main__":
    print(json.dumps(freeze(), indent=2))
