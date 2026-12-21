"""Offline only. Render synthetic image tuning data and compare saved predictions."""

import argparse
import hashlib
import html
import json
import math
import random
from pathlib import Path
from statistics import mean

from PIL import Image, ImageDraw, ImageFilter, ImageFont
from bs4 import BeautifulSoup

from doc_web.literal_fidelity import SourcePageReview
from doc_web.literal_tables import compare_tables
from modules.common.literal_table_review import _validate_bbox, _validate_table_html
from modules.common.table_source_review import POLICY, INPUT_LIMIT, MODEL

# Columns, body rows, grouped header width (0 = flat), first column row span.
LAYOUTS = {
    "train": [
        (3, 4, 0, 1),
        (4, 4, 2, 1),
        (5, 5, 0, 2),
        (4, 6, 0, 1),
        (5, 3, 3, 1),
        (3, 6, 2, 2),
        (4, 5, 0, 3),
        (5, 4, 2, 2),
        (3, 5, 0, 2),
        (4, 3, 3, 1),
    ],
    "validation": [(5, 4, 0, 1), (4, 6, 3, 2)],
    "test": [(3, 7, 0, 3), (5, 5, 4, 1), (4, 6, 2, 3)],
}
FONTS = Path("/System/Library/Fonts/Supplemental")
BASE = "gemini-3.5-flash-lite"
ROOT = Path("output/story282-v1")
RESOLUTION = {"level": "MEDIA_RESOLUTION_HIGH"}


def compact(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def render(layout, seed):
    n, rows, group, span = layout
    rng = random.Random(seed)
    font_name = rng.choice(
        ["Arial", "Georgia", "Courier New", "Verdana", "Times New Roman"]
    )
    size = rng.randrange(21, 27)
    fonts = [
        ImageFont.truetype(str(FONTS / (font_name + suffix + ".ttf")), size)
        for suffix in ("", " Bold")
    ]
    x, y = rng.randrange(36, 85), rng.randrange(65, 100)
    widths = [rng.randrange(176, 211) for _ in range(n)]
    edges = [x + sum(widths[:i]) for i in range(n + 1)]
    h = rng.randrange(48, 63)
    headers = 1 + bool(group)
    bottom = y + h * (headers + rows)
    image = Image.new("RGB", (edges[-1] + x, bottom + 50), "white")
    draw = ImageDraw.Draw(image)
    draw.text(
        (x, 14),
        rng.choice(
            ["Sample log", "Transit ledger", "Batch register", "Station readings"]
        ),
        font=fonts[1],
        fill="#213348",
    )
    shade = rng.choice(["#d7e5eb", "#ede7d9", "#e1e5dd", "#dedede"])
    lines = []
    holds = []

    def cell(row, col, text, cs=1, rs=1, damage=False):
        tag = "th" if row < headers else "td"
        left, top, right, end = (
            edges[col],
            y + h * row,
            edges[col + cs],
            y + h * (row + rs),
        )
        draw.rectangle(
            (left, top, right, end),
            outline="#34393e",
            width=2,
            fill=shade if tag == "th" else "white",
        )
        font = fonts[int(tag == "th")]
        if font.getlength(text) > right - left - 14:
            raise ValueError("text overflow")
        draw.text(
            (left + 9, (top + end) // 2), text, font=font, anchor="lm", fill="#161616"
        )
        if damage:
            # Obliterate every glyph. No hidden answer or label in the PNG.
            draw.rectangle(
                (left + 5, top + 4, right - 5, end - 4),
                fill=rng.choice(["#232323", "#606060", "#383838"]),
            )
            if seed % 2:
                for k in range(top + 6, end - 5, 4):
                    draw.line((left + 7, k, right - 8, k + 2), fill="#999999")
            holds.append(
                dict(
                    row=row,
                    cell=len(lines[-1]),
                    reason="Cell is obscured.",
                    alternatives=[],
                )
            )
            text = ""
        attrs = (f' colspan="{cs}"' if cs > 1 else "") + (
            f' rowspan="{rs}"' if rs > 1 else ""
        )
        lines[-1].append(f"<{tag}{attrs}>{html.escape(text)}</{tag}>")

    if group:
        lines.append([])
        for j in range(n - group):
            cell(0, j, "Key" if j == 0 else "Area")
        cell(0, n - group, rng.choice(["Readings", "Audit & notes", "Series B"]), group)
    lines.append([])
    titles = rng.choice(
        [
            ["Lot", "Ref.", "Value", "Note", "Zone"],
            ["Bin", "ID", "Qty.", "Marks", "Unit"],
            ["Route", "Stop", "Fare", "Flag", "Bay"],
            ["Vial", "Code", "pH", "QC", "Rack"],
        ]
    )
    for j, title in enumerate(titles[:n]):
        cell(headers - 1, j, title)
    damaged = (rng.randrange(rows), rng.randrange(1, n)) if seed % 5 == 0 else None
    for i in range(rows):
        lines.append([])
        values = [
            f"B{rng.randrange(999):03}",
            rng.choice(["O0", "B8", "Z7", "0O", "S5"]) + str(rng.randrange(100)),
            rng.choice(["", "-", "<5", "A&B", f"{rng.uniform(-9, 99):.2f}"]),
            rng.choice(["", "", "—", "R&D", "n/a", "errr."]),
            rng.choice(["NW", "E/3", "S-1"]),
        ]
        for j, value in enumerate(values[:n]):
            if j == 0 and 0 < i < span:
                continue
            cell(
                headers + i,
                j,
                value,
                rs=span if i == j == 0 else 1,
                damage=damaged == (i, j),
            )
    if seed % 3 == 0:
        image = image.filter(ImageFilter.GaussianBlur(0.55))
    table = (
        "<table>"
        + "".join("<tr>" + "".join(line) + "</tr>" for line in lines)
        + "</table>"
    )
    label = dict(
        source_table_count=1,
        tables=[
            dict(bbox=[x, y, edges[-1], bottom], html=table, uncertain_cells=holds)
        ],
    )
    return image, label


def example(uri, label):
    return {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        "fileData": {"mimeType": "image/png", "fileUri": uri},
                        "mediaResolution": RESOLUTION,
                    },
                    {"text": POLICY},
                ],
            },
            {"role": "model", "parts": [{"text": compact(label)}]},
        ]
    }


def estimate(rows):
    # Sensitivity only. The training tokenizer and wrappers determine billing.
    text_bytes = sum(len((POLICY + compact(row)).encode()) for row in rows)
    return dict(
        examples=len(rows),
        text_bytes=text_bytes,
        epochs=3,
        usd_scenarios={
            str(b): round((1120 * len(rows) + text_bytes / b) * 3 * 3 / 1e6, 4)
            for b in (1, 2, 3, 4)
        },
    )


def build(root):
    root.mkdir(parents=True, exist_ok=False)
    records = []
    for split, layouts in LAYOUTS.items():
        folder = root / split
        folder.mkdir()
        for layout in layouts:
            for _ in range(10):
                number = len(records) + 1
                image, label = render(layout, 282000 + number)
                name = f"{split}/{number:03}.png"
                image.save(root / name)
                records.append(
                    dict(
                        image=name,
                        layout=layout,
                        split=split,
                        sha256=digest((root / name).read_bytes()),
                        gold=label,
                    )
                )
        rows = [r for r in records if r["split"] == split]
        (folder / "gold.jsonl").write_text(
            "".join(compact(r["gold"]) + "\n" for r in rows)
        )
        if split != "test":
            (folder / "gemini.template.jsonl").write_text(
                "".join(
                    compact(
                        example("gs://REPLACE_BUCKET/story282/" + r["image"], r["gold"])
                    )
                    + "\n"
                    for r in rows
                )
            )
    manifest = [
        {k: v for k, v in r.items() if k != "gold"}
        | {"label_sha256": digest(compact(r["gold"]).encode())}
        for r in records
    ]
    (root / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return verify(root)


def assess(gold, prediction, size):
    page = SourcePageReview.model_validate(prediction)
    if page.source_table_count != 1:
        return {"inventory": False}
    actual = page.tables[0]
    expected = gold["tables"][0]
    target = {(u["row"], u["cell"]) for u in expected["uncertain_cells"]}
    found = [(u.row, u.cell) for u in actual.uncertain_cells]
    # Diagnostic transcription of a held cell has no known true value.
    soup = BeautifulSoup(actual.html, "html.parser")
    markup = not _validate_table_html(actual.html, 1, require_only_tables=True)
    for tag in soup.find_all(True):
        if tag.name not in {"table", "thead", "tbody", "tr", "td", "th"} or set(
            tag.attrs
        ) - {"rowspan", "colspan"}:
            markup = False
    for row, col in target:
        try:
            soup.find_all("tr")[row].find_all(["td", "th"], recursive=False)[
                col
            ].clear()
        except IndexError:
            markup = False
    comp = compare_tables(expected["html"], str(soup))
    return {
        "markup": markup,
        "structure": comp["structure_pass"],
        "text": comp["text_pass"],
        "holds": len(found) == len(target) and set(found) == target,
        "bbox": _validate_bbox(actual.bbox, *size)
        and max(abs(x - y) for x, y in zip(actual.bbox, expected["bbox"])) <= 12,
    }


def read_lines(path):
    return [json.loads(s) for s in path.read_text().splitlines()]


def verify(root):
    manifest = json.loads((root / "manifest.json").read_text())
    expected = [
        (s, list(layout))
        for s, layouts in LAYOUTS.items()
        for layout in layouts
        for _ in range(10)
    ]
    if [(m["split"], m["layout"]) for m in manifest] != expected or len(
        {layout for layouts in LAYOUTS.values() for layout in layouts}
    ) != 15:
        raise ValueError("layout or split mismatch")
    seen = set()
    summary = {}
    for split, layouts in LAYOUTS.items():
        rows = [r for r in manifest if r["split"] == split]
        labels = read_lines(root / split / "gold.jsonl")
        count = 0
        for row, gold in zip(rows, labels, strict=True):
            name = row["image"]
            if (
                name != f"{split}/{len(seen) + 1:03}.png"
                or digest((root / name).read_bytes()) != row["sha256"]
                or digest(compact(gold).encode()) != row["label_sha256"]
            ):
                raise ValueError("fixture integrity")
            with Image.open(root / name) as image:
                pixel = digest(image.convert("RGB").tobytes())
                if pixel in seen or not all(assess(gold, gold, image.size).values()):
                    raise ValueError("duplicate or invalid fixture " + name)
                seen.add(pixel)
            count += len(gold["tables"][0]["uncertain_cells"])
        if split != "test":
            template = read_lines(root / split / "gemini.template.jsonl")
            if template != [
                example("gs://REPLACE_BUCKET/story282/" + r["image"], g)
                for r, g in zip(rows, labels)
            ]:
                raise ValueError("template mismatch")
        summary[split] = dict(pages=len(rows), layouts=len(layouts), holds=count)
    return {
        "estimate": estimate(read_lines(root / "train/gold.jsonl")),
        "manifest": digest((root / "manifest.json").read_bytes()),
        "splits": summary,
    }


def score(root, split, path, tuned):
    seal = verify(root)["manifest"]
    rows = [
        r
        for r in json.loads((root / "manifest.json").read_text())
        if r["split"] == split
    ]
    labels = read_lines(root / split / "gold.jsonl")
    predictions = read_lines(path)
    if tuned in (BASE, MODEL) or (not tuned and split != "validation"):
        raise ValueError("distinct tuned endpoint required")
    results = {}
    arms = [BASE, MODEL] + ([tuned] if tuned else [])
    for arm in arms:
        items = [p for p in predictions if p["model"] == arm]
        lookup = {p["sha256"]: p for p in items}
        if len(items) != len(rows) or set(lookup) != {r["sha256"] for r in rows}:
            raise ValueError("missing, repeated or unknown prediction")
        failures = {}
        for row, gold in zip(rows, labels):
            p = lookup[row["sha256"]]
            tokens = p["counted_input"]
            if (
                type(tokens) is not int
                or not 0 < tokens <= INPUT_LIMIT
                or type(p["billed_input"]) is not int
                or p["billed_input"] != tokens
                or p["manifest"] != seal
                or any(
                    type(p[k]) not in (int, float)
                    or not math.isfinite(p[k])
                    or p[k] <= 0
                    for k in ("usd", "seconds")
                )
            ):
                raise ValueError("invalid accounting or seal")
            with Image.open(root / row["image"]) as image:
                try:
                    checks = assess(gold, p["prediction"], image.size)
                except ValueError:
                    checks = {"schema": False}
            if not all(checks.values()):
                failures[row["image"]] = [k for k, v in checks.items() if not v]
        results[arm] = dict(
            passed=len(rows) - len(failures),
            total=len(rows),
            failures=failures,
            usd=sum(p["usd"] for p in items),
            seconds_mean=mean(p["seconds"] for p in items),
        )
    if len(predictions) != len(arms) * len(rows):
        raise ValueError("unexpected model")
    sol = results[MODEL]
    for arm in [a for a in arms if a != MODEL]:
        item = results[arm]
        item["savings_fraction"] = 1 - item["usd"] / sol["usd"]
        item["screen_pass"] = (
            not item["failures"]
            and item["usd"] <= 0.8 * sol["usd"]
            and item["seconds_mean"] <= sol["seconds_mean"]
        )
    return {
        "offline_comparison_only": True,
        "manifest": seal,
        "split": split,
        "arms": results,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["build", "verify", "score"])
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--split", choices=["validation", "test"], default="validation")
    parser.add_argument("--responses", type=Path)
    parser.add_argument("--tuned")
    args = parser.parse_args()
    if args.action != "build":
        frozen = json.loads(
            Path(
                "docs/evals/evidence/109-table-specialization/summary.json"
            ).read_text()
        )
        if digest((args.root / "manifest.json").read_bytes()) != frozen["manifest"]:
            parser.error("manifest differs from the frozen pilot")
    if args.action == "score":
        if not args.responses or (args.split == "test" and not args.tuned):
            parser.error("score requires --responses and test also requires --tuned")
        report = score(args.root, args.split, args.responses, args.tuned)
    else:
        report = {"build": build, "verify": verify}[args.action](args.root)
    print(json.dumps(report, indent=2))
