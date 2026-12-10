"""Install a local Python strategy after an explicit source-hash approval."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from .data import atomic_write
from .library import TRUSTED


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("identifier", help="id@1.0.0, matching STRATEGY")
    parser.add_argument("--sha256", required=True, help="SHA-256 of reviewed source")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z][a-z0-9_]{2,30}@[0-9]+\.[0-9]+\.[0-9]+", args.identifier):
        parser.error("Identificador o versión inválidos")
    if args.source.suffix != ".py":
        parser.error("Se requiere un archivo Python local")
    raw = args.source.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != args.sha256:
        parser.error("El hash no coincide")
    compile(raw, str(args.source), "exec")
    target = TRUSTED / f"{args.identifier}.py"
    TRUSTED.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as file:
        file.write(raw)
    atomic_write(target.with_suffix(".json"), json.dumps({"sha256": digest}).encode())


if __name__ == "__main__":
    main()
