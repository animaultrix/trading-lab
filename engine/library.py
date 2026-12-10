"""Metadata and a bounded declarative strategy format."""
import hashlib
import importlib.util
import json
import re
import os
import sys
from math import isfinite, isclose
from pathlib import Path

LIBRARY = Path(__file__).parent / "library_data"
TRUSTED = LIBRARY / "trusted"
SPECS = {
    "length": (2, 400), "fast": (2, 400), "slow": (2, 400),
    "entry": (2, 400), "exit": (2, 400), "factor": (.1, 20),
    "sma": (2, 400), "ema": (2, 200), "slope": (1, 100), "reg": (0, 60),
}


def validate_document(doc):
    if not isinstance(doc, dict) or set(doc) != {"id", "version", "name", "description", "rule", "defaults"}:
        raise ValueError("JSON: se requieren id, version, name, description, rule y defaults")
    if not isinstance(doc["id"], str) or not re.fullmatch(r"[a-z][a-z0-9_]{2,30}", doc["id"]):
        raise ValueError("Identificador inválido")
    if not isinstance(doc["version"], str) or not re.fullmatch(r"[0-9]{1,6}\.[0-9]{1,6}\.[0-9]{1,6}", doc["version"]):
        raise ValueError("Versión inválida; formato 1.0.0")
    if any(not isinstance(doc[k], str) or not 1 <= len(doc[k]) <= 300 for k in ("name", "description")):
        raise ValueError("Nombre o descripción inválidos")
    keys = {"close_above_sma": {"length"}, "sma_above_sma": {"fast", "slow"}}
    rule, defaults = doc["rule"], doc["defaults"]
    if not isinstance(rule, str) or rule not in keys or not isinstance(defaults, dict) or set(defaults) != keys[rule]:
        raise ValueError("Regla o parámetros incompatibles")
    for key, value in defaults.items():
        validate_parameter(key, value)
    if "fast" in defaults and defaults["fast"] >= defaults["slow"]:
        raise ValueError("fast debe ser menor que slow")
    return f'{doc["id"]}@{doc["version"]}'


def validate_parameter(key, value):
    low, high = SPECS[key]
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError(f"{key} fuera del rango [{low}, {high}]")
    if key != "factor" and type(value) is not int:
        raise ValueError(f"{key} debe ser un entero")
    if key == "reg" and value == 1:
        raise ValueError("reg debe ser 0 o ≥ 2")


def parameter_specs(defaults, declared=None):
    if declared is None:
        return {key: dict(default=value, type="decimal" if key == "factor" else "integer",
                          min=SPECS[key][0], max=SPECS[key][1], step=.1 if key == "factor" else 1)
                for key, value in defaults.items()}
    if not isinstance(declared, dict) or len(declared) > 40:
        raise ValueError("Parámetros Python inválidos")
    for key, spec in declared.items():
        if not re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]{0,63}", key) or not isinstance(spec, dict):
            raise ValueError("Definición de parámetro inválida")
        kind = spec.get("type")
        if kind not in {"integer", "decimal", "boolean", "choice"}:
            raise ValueError(f"{key}: tipo inválido")
        if kind == "choice" and (not isinstance(spec.get("options"), list) or not spec["options"]
                                 or any(type(x) is not str for x in spec["options"])
                                 or len(set(spec["options"])) != len(spec["options"])):
            raise ValueError(f"{key}: opciones inválidas")
        if kind in {"integer", "decimal"}:
            for field in ("min", "max", "step"):
                v = spec.get(field)
                if v is not None and (type(v) not in (int, float) or not isfinite(v)
                                      or (kind == "integer" and type(v) is not int)):
                    raise ValueError(f"{key}: {field} inválido")
            if spec.get("step", 1) <= 0 or spec.get("min", -float("inf")) > spec.get("max", float("inf")):
                raise ValueError(f"{key}: límites o incremento inválidos")
        validate_value(key, spec.get("default"), spec)
        grid = spec.get("optimization", [])
        if not isinstance(grid, list) or len(grid) > 100:
            raise ValueError(f"{key}: rejilla inválida")
        for value in grid:
            validate_value(key, value, spec)
    return declared


def validate_value(key, value, spec):
    kind = spec["type"]
    if kind == "boolean":
        valid = type(value) is bool
    elif kind == "choice":
        valid = type(value) is str and value in spec["options"]
    else:
        valid = (
            (type(value) is int or (kind == "decimal" and type(value) is float))
            and isfinite(value) and spec.get("min", -float("inf")) <= value <= spec.get("max", float("inf"))
        )
        if valid and "step" in spec:
            offset = (value - spec.get("step_base", spec.get("min", 0))) / spec["step"]
            valid = isfinite(offset) and isclose(offset, round(offset), rel_tol=0, abs_tol=1e-8)
    if not valid:
        raise ValueError(f"{key}: valor incompatible con su esquema")


def documents():
    if LIBRARY.exists():
        for path in sorted(LIBRARY.glob("*.json")):
            doc = json.loads(path.read_text(encoding="utf-8"))
            yield validate_document(doc), doc


def import_document(doc):
    key = validate_document(doc)
    LIBRARY.mkdir(exist_ok=True)
    try:
        with (LIBRARY / f"{key}.json").open("x", encoding="utf-8") as file:
            json.dump(doc, file, ensure_ascii=False, indent=2)
    except FileExistsError as exc:
        raise ValueError("La versión ya existe. Usa una versión nueva.") from exc
    return key


def trusted_modules():
    """Load exact locally approved Python source. Never called on uploaded content."""
    if os.environ.get("TRADING_LAB_TRUSTED_PYTHON") != "1":
        return
    for manifest in sorted(TRUSTED.glob("*.json")):
        approval = json.loads(manifest.read_text())
        path = manifest.with_suffix(".py")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != approval["sha256"]:
            raise ValueError(f"El módulo {path.name} cambió desde su autorización")
        spec = importlib.util.spec_from_file_location("trading_lab_" + approval["sha256"], path)
        module = importlib.util.module_from_spec(spec)
        if Path(importlib.util.cache_from_source(str(path))).exists():
            raise ValueError(f"Elimina la caché .pyc de {path.name} antes de importar")
        previous = sys.dont_write_bytecode
        try:
            sys.dont_write_bytecode = True
            spec.loader.exec_module(module)
        finally:
            sys.dont_write_bytecode = previous
        meta = module.STRATEGY
        key = f'{meta["id"]}@{meta["version"]}'
        if key != manifest.stem or not any(callable(getattr(module, fn, None))
                                           for fn in ("signals", "create", "create_advanced")):
            raise ValueError("Identidad o función signals incompatible")
        specs = parameter_specs(meta.get("defaults", {}), meta.get("parameters"))
        if "parameters" not in meta:
            for param, spec in specs.items():
                validate_parameter(param, spec["default"])
        meta = {**meta, "parameters": specs, "defaults": {k: v["default"] for k, v in specs.items()},
                "custom_parameters": "parameters" in meta}
        yield key, meta, module
