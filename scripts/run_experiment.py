"""CLI for the same pipeline used by the API."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from paperproof.experiments import run_experiment  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description="PaperProof bağımsız kâğıt deneyleri")
    parser.add_argument("--mode", choices=["demo", "real"], default="demo")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    try:
        summary = run_experiment(args.mode, ROOT, args.seed)
    except (ValueError, FileNotFoundError) as exc:
        parser.error(str(exc))
    print(summary["label"], summary["run_id"], f"{summary['papers']} kâğıt, {summary['images']} çekim")
    for line in summary["warnings"]:
        print(line)
    for r in summary["methods"]:
        print(f"{r['name']}  FAR {r['far']:.2%}  FRR {r['frr']:.2%}  "
              f"belirsiz {r['inconclusive']:.2%}  düşük kalite {r['low_quality']:.2%}")
    print(ROOT / "reports" / args.mode / "summary.json")


if __name__ == "__main__":
    main()
