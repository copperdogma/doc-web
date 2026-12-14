"""Settle confirmed upstream rejections and verify the frozen Doc Web requests."""
import argparse
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from benchmarks.scripts import scout129_docweb as run  # noqa: E402


def require(test, message):
    if not test:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["recover", "close", "verify"])
    parser.add_argument("lane", nargs="?", choices=["ocr", "crop"])
    args = parser.parse_args()
    matrix = run.load(run.E / "matrix.json")
    require(matrix["caps_nanousd"] == run.CAPS and sum(run.CAPS.values()) == 8_000_000_000, "caps")
    for file, digest in matrix["files"].items():
        require(run.digest((ROOT / file).read_bytes()) == digest, file)
    for key in matrix["cases"]:
        run.body_for(matrix, key)
    for lane in ([args.lane] if args.lane else run.CAPS):
        path = run.E / f"wallet-{lane}.json"
        ledger = run.load(path)
        expected = 0 if lane == "table" else (1 if args.mode == "recover" else 2)
        require(len(ledger["calls"]) == expected, "unexpected call count")
        require(ledger["closed"] == (args.mode == "verify"), "wallet state")
        for n, event in enumerate(ledger["calls"]):
            row, raw = run.body_for(matrix, event["slot"])
            body = json.loads(raw)
            require(event["request_sha256"] == row["digest"] and row["lane"] == lane, "request")
            require(body["model"] == run.ALIAS and body["provider"] == run.ROUTE, "route")
            require(body["max_tokens"] == 32768 and body["reasoning"] == {"effort": "high"}, "budget")
            require(not ({"tools", "plugins", "web_search_options"} & body.keys()), "extra services")
            if n:
                require(event["request_sha256"] == ledger["calls"][0]["request_sha256"], "recovery")
            receipt = run.RAW / (event["attempt"] + ".response.json")
            require(run.digest(receipt.read_bytes()) == event["response_sha256"], "response")
            data = run.load(receipt)
            require(not ({"id", "usage", "choices"} & data.keys()), "possible generation")
            require(event["http"] == data["error"]["code"] == 429, "expected capacity error")
            metadata = data["error"]["metadata"]
            require(metadata["provider_name"] == "Cloudflare"
                    and metadata["limit_source"] == "upstream_provider_shared_pool", "different error")
            if args.mode == "verify":
                require(event["cost_nanousd"] == 0 and event["limit_source"] == metadata["limit_source"], "charge")
            else:
                event.update(limit_source=metadata["limit_source"], provider="Cloudflare",
                             state="recoverable" if n == 0 else "capacity-stop",
                             cost_nanousd=0, billing="https://openrouter.ai/pricing")
        if args.mode == "recover":
            require(args.lane, "specify exactly one lane")
            time.sleep(max(0, receipt.stat().st_mtime + 95 - time.time()))
            run.save(path, ledger)
            run.send(event["slot"], recovery=True)
        elif args.mode == "close":
            ledger.update(closed=True, accounted_known_nanousd=0, unknown_reserved_nanousd=0)
            run.save(path, ledger)
        else:
            require(ledger["accounted_known_nanousd"] == ledger["unknown_reserved_nanousd"] == 0, "totals")
            print(lane, expected, "verified, zero charge and exposure")


if __name__ == "__main__":
    main()
