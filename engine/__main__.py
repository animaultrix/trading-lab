import argparse
import json
from pathlib import Path

from .study import run


def main():
    parser = argparse.ArgumentParser(description="Trading Lab daily spot research")
    parser.add_argument("config", type=Path)
    parser.add_argument("--cache", type=Path, default=Path("engine/data"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    if args.out.exists():
        parser.error("--out must be a new directory")
    try:
        from .provenance import tracked
        from .workbench import local_strategy_sources
        config = json.loads(args.config.read_text(encoding="utf-8"))
        with tracked(args.out, config, "study", local_strategy_sources(config)):
            run(config, args.cache, args.out, args.offline)
    except (ValueError, KeyError, OSError) as exc:
        parser.exit(1, f"Study failed: {exc}\n")
    print(args.out / "report.html")


if __name__ == "__main__":
    main()
