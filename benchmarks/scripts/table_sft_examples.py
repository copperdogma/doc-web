"""Scout 134 single-use two-example prompt. Never send test examples or test labels."""

import json
import sys
from pathlib import Path
from benchmarks.scripts.table_sft_live import gemini, require, save, EVIDENCE
from benchmarks.scripts.table_sft_preflight import (
    ROOT,
    BASE,
    GEMINI,
    requests,
    digest,
    compact,
    freeze,
)
from benchmarks.scripts.table_sft import read_lines
from benchmarks.scripts.table_sft_audit import audit

OUT = Path("output/story282-examples")
LIMIT = 500_000_000
GUIDE = """Use the worked examples for format only. Return the TARGET table only.
Find the outside borders of the grid, excluding title and margins. Write bbox in
original pixels [left x, top y, right x, bottom y]. If locating on a 0–1000 grid,
multiply x by target width/1000 and y by target height/1000 and round. Check
0 <= left < right <= width and 0 <= top < bottom <= height.
A solid dark block or striped patch covering a cell requires an uncertain_cells
entry and empty HTML text. A visibly blank cell stays empty without a flag.
Index rows from zero including every header row. Within each row count only
explicit cells, skipping positions occupied by earlier rowspans.
Preserve short hyphen versus long em dash and distinguish 0, O and o using
nearby glyphs in the same font. Only flag genuine unresolved ambiguity."""


def prepare():
    plan = freeze()
    require(plan == json.loads((EVIDENCE / "preflight.json").read_text()), "plan drift")
    examples = [{"text": GUIDE}]
    labels = read_lines(ROOT / "train/gold.jsonl")
    for n in (5, 77):
        parts = requests(ROOT / f"train/{n:03}.png")[BASE]["contents"][0]["parts"]
        examples.extend(
            [
                {"text": "Worked example"},
                *parts,
                {"text": "Correct response: " + compact(labels[n - 1])},
            ]
        )
    for row in plan["requests"]:
        path = ROOT / row["image"]
        require(path.parent == ROOT / "validation", "wrong split")
        body = requests(path)[BASE]
        require(
            digest(compact(body).encode()) == row["request_hashes"][BASE], "base drift"
        )
        body["contents"][0]["parts"][:0] = examples + [
            {"text": "TARGET. Answer for this final image only."}
        ]
        yield row, body


def schedule():
    return [
        {
            "image": r["image"],
            "sha256": r["sha256"],
            "body": digest(compact(b).encode()),
        }
        for r, b in prepare()
    ]


def live():
    plan = json.loads((EVIDENCE / "examples-plan.json").read_text())
    require(plan == schedule() and len(audit()) == 40, "plan or controls invalid")
    OUT.mkdir()
    save(OUT / "plan.json", plan)
    spent = 0
    with (OUT / "candidate.jsonl").open("x") as fp:
        for step, (row, body) in zip(plan, prepare(), strict=True):
            require(spent + GEMINI * 1000 <= LIMIT, "budget exhausted")
            require(step["body"] == digest(compact(body).encode()), "prompt drift")
            folder = OUT / Path(row["image"]).stem
            folder.mkdir()
            receipt, pred = gemini(folder, body)
            require(0 < receipt["nano_usd"] <= GEMINI * 1000, "unsettled")
            spent += receipt["nano_usd"]
            fp.write(
                compact(
                    dict(
                        **receipt,
                        sha256=row["sha256"],
                        prediction=pred,
                        usd=receipt["nano_usd"] / 1e9,
                        manifest=json.loads((EVIDENCE / "summary.json").read_text())[
                            "manifest"
                        ],
                    )
                )
                + "\n"
            )
            fp.flush()
            print(row["image"], spent, flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["plan"]:
        save(EVIDENCE / "examples-plan.json", schedule())
    elif sys.argv[1:] == ["--approved-live"]:
        live()
