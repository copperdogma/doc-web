"""Fresh capacity check. Keep the earlier runs' wire settings and paths immutable."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from benchmarks.scripts import scout129_docweb as run  # noqa: E402

run.E = ROOT / "docs/evals/evidence/106-ds1214"
run.RAW = ROOT / "output/fixtures/scout129-ds1214-retry"
run.ROUTER_RESERVE = 192_000_000


def main():
    if sys.argv[1] == "freeze":
        run.freeze()
        matrix = run.load(run.E / "matrix.json")
        earlier = run.load(ROOT / "docs/evals/evidence/104-ds1214/matrix.json")
        for key, row in matrix["cases"].items():
            if row["digest"] != earlier["cases"][key]["digest"]:
                raise ValueError(f"{key} request drift")
        for name in [Path(__file__), ROOT / "benchmarks/scripts/scout129_receipts.py"]:
            matrix["files"][str(name.relative_to(ROOT))] = run.digest(name.read_bytes())
        run.save(run.E / "matrix.json", matrix)
    elif sys.argv[1] in {"recover", "verify", "close"}:
        from benchmarks.scripts import scout129_receipts
        scout129_receipts.main()
    else:
        run.main()


if __name__ == "__main__":
    main()
