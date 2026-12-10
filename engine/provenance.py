"""Local shadow ledger. Records evidence without changing strategy decisions."""
import hashlib
import json
import os
import platform
import signal
import sqlite3
import sys
import threading
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "docs/research_protocol_original_v1.md"
PROTOCOL_SHA = "d33a57e6849d158cec9e9e112fc7db9cf01695b6bbefa71d9d195af0b23afbf0"
ACTIVE = ContextVar("research_audit", default=None)
STATES = {"DEVELOPMENT", "OBSERVED", "SEALED", "VALIDATION_OPENED", "PROSPECTIVE"}


def utc():
    return datetime.now(timezone.utc).isoformat()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(namespace, value):
    return digest(canonical([namespace, value]))


def strategy_key(name):
    identifier, _, version = name.partition("@")
    return {"family": "mayer" if identifier == "mayer" else identifier,
            "id": identifier, "version": version or None}


class Ledger:
    def __init__(self, path=None):
        self.root = Path(path or os.environ.get("TRADING_LAB_LEDGER", ROOT / "engine/research_registry"))
        self.root.mkdir(parents=True, exist_ok=True)
        self.db = self.root / "ledger.sqlite3"
        with sqlite3.connect(self.db) as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS events (
                    seq INTEGER PRIMARY KEY, key TEXT UNIQUE NOT NULL, execution TEXT NOT NULL,
                    kind TEXT NOT NULL, at_utc TEXT NOT NULL, payload TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS execution_events ON events(execution, seq);
                CREATE TRIGGER IF NOT EXISTS events_no_update BEFORE UPDATE ON events
                    BEGIN SELECT RAISE(ABORT, 'append only'); END;
                CREATE TRIGGER IF NOT EXISTS events_no_delete BEFORE DELETE ON events
                    BEGIN SELECT RAISE(ABORT, 'append only'); END;
            """)

    def event(self, execution, kind, payload, *, key=None):
        with sqlite3.connect(self.db, timeout=30) as db:
            db.execute("INSERT INTO events(key,execution,kind,at_utc,payload) VALUES(?,?,?,?,?) "
                       "ON CONFLICT(key) DO NOTHING",
                       (key or uuid4().hex, execution, kind, utc(), canonical(payload).decode("utf-8")))

    def events(self, execution):
        with sqlite3.connect(self.db) as db:
            return [(kind, json.loads(payload)) for kind, payload in db.execute(
                "SELECT kind,payload FROM events WHERE execution=? ORDER BY seq", (execution,))]

    def put(self, raw):
        sha = digest(raw)
        target = self.root / "sha256" / sha
        target.parent.mkdir(exist_ok=True)
        if not target.exists():
            with NamedTemporaryFile(dir=target.parent, delete=False) as handle:
                pending = Path(handle.name)
                handle.write(raw)
                handle.flush()
                os.fsync(handle.fileno())
            try:
                os.link(pending, target)
            except FileExistsError:
                pass
            finally:
                pending.unlink()
        if digest(target.read_bytes()) != sha:
            raise ValueError(f"Objeto alterado: {sha}")
        return sha

    def verify(self, sha):
        def verify_object(key):
            if len(key) != 64 or any(c not in "0123456789abcdef" for c in key):
                raise ValueError("Hash inválido")
            raw = (self.root / "sha256" / key).read_bytes()
            if digest(raw) != key:
                raise ValueError(f"Objeto alterado: {key}")
            return raw
        manifest = json.loads(verify_object(sha))
        for item in manifest["objects"]:
            verify_object(item["sha256"])
        return manifest

    def exposure(self, execution, *, family, symbol, interval, start, end, state, reason, decision=None):
        if state not in STATES or not start < end or not reason.strip():
            raise ValueError("Evento de exposición inválido")
        self.event(execution, "exposure", dict(family=family, symbol=symbol, interval=interval,
                    start=start, end=end, state=state, reason=reason, decision=decision))


class Trace:
    def __init__(self, ledger, out, config, action):
        self.ledger, self.out, self.config = ledger, out, config
        self.execution = uuid4().hex
        self.retry_of = config.get("retry_of")
        technical = {k:v for k,v in config.items() if k not in
                     {"retry_of","experiment_name","internal","kind","offline","strategy_versions","planned_combinations"}}
        self.configuration = identity("run-config-v1", technical)
        if self.retry_of:
            previous = ledger.events(self.retry_of)
            started = next((value for kind,value in previous if kind == "started"),{})
            if not any(kind in {"failed","aborted","completed"} for kind,_ in previous) or started.get("configuration") != self.configuration:
                raise ValueError("El reintento requiere una ejecución terminada con la misma configuración")
        self.campaign = identity("campaign-v1", [action,config.get("campaign_id"),self.configuration])
        self.objects = []
        self.started = utc()

    def object(self, name, raw):
        item = {"name":name, "sha256":self.ledger.put(raw)}
        if item not in self.objects:
            self.objects.append(item)
        return item["sha256"]

    def publish(self, stage):
        manifest = dict(schema=1, mode="shadow", protocol_version="1.0", protocol_sha256=self.protocol,
                        stage=stage, execution=self.execution, campaign=self.campaign,
                        configuration=self.configuration, retry_of=self.retry_of, report_id=self.out.name,
                        started_at=self.started, recorded_at=utc(), seeds=self.config.get("seeds"),
                        environment={"python":sys.version, "platform":platform.platform()},
                        strategies=[{"version_source":"registry_default" if "@" not in n else "identifier",
                                     **strategy_key(n), "version":strategy_key(n)["version"] or "1.0.0"}
                                    for n in self.names], objects=list(self.objects))
        sha = self.ledger.put(canonical(manifest))
        self.ledger.event(self.execution, "manifest", {"stage":stage,"sha256":sha})
        return sha

    def begin(self, seed_paths=()):
        self.names = list(self.config.get("strategies", {})) or [self.config.get("strategy", "unknown")]
        self.protocol = self.object(SOURCE, (ROOT / SOURCE).read_bytes())
        if self.protocol != PROTOCOL_SHA:
            raise ValueError("El original del protocolo v1.0 no coincide con su SHA-256")
        self.object("requested-config.json", canonical(self.config))
        paths = list((ROOT / "engine").glob("*.py")) + list((ROOT / "strategies").glob("*.pine"))
        paths += list((ROOT / "strategies").glob("*.txt")) + list(seed_paths)
        paths += [ROOT / "STRATEGY_FORMAT.md"]
        for path in sorted(set(paths)):
            self.object(str(path.relative_to(ROOT)), path.read_bytes())
        self.ledger.event(self.execution, "started", dict(campaign=self.campaign,
                          configuration=self.configuration,retry_of=self.retry_of,
                          report_id=self.out.name,pid=os.getpid()))
        self.publish("intent")

    def history(self, symbol, interval, start, end, bars, sources):
        content = canonical([dict(asdict(b), day=b.day.isoformat()) for b in bars])
        normalized = self.object(f"{symbol}/{interval}/{start}_{end}/normalized.json",content)
        self.object(f"{symbol}/{interval}/{start}_{end}/coverage.json",
                    canonical(dict(symbol=symbol, interval=interval, start=str(start), end=str(end),
                                   count=len(bars), archives=sources, normalized=normalized)))
        for name in self.names:
            self.ledger.exposure(self.execution, family=strategy_key(name)["family"], symbol=symbol,
                                 interval=interval,start=str(start),end=str(end),state="OBSERVED",
                                 reason="Lectura real por flujo legado en modo sombra; no implica cegamiento")
        self.publish("inputs")

    def simulation(self, name, params, symbol, start, end, stage, scenario, *, eligible=False):
        candidate = identity("candidate-v1", [strategy_key(name), params])
        if eligible:
            self.ledger.event(self.execution, "candidate", dict(candidate=candidate,
                              strategy=strategy_key(name), params=params, campaign=self.campaign),
                              key=identity("candidate-event",[self.execution,candidate]))
        self.ledger.event(self.execution, "simulation", dict(candidate=candidate,strategy=name,
                          symbol=symbol,start=str(start),end=str(end),stage=stage,scenario=scenario))

    def decision(self, name, params, scope, right, stage, count, mode):
        selected = identity("candidate-v1",[strategy_key(name),params])
        key = identity("decision-v1",[self.execution,name,scope,str(right),stage])
        self.ledger.event(self.execution,"selection",dict(id=key, selected=selected, scope=scope,
                          strategy=name, through=str(right), stage=stage, alternatives=count,
                          opportunity=mode != "fixed" and name != "hold" and count > 1, mode=mode),key=key)


@contextmanager
def tracked(out, config, action, seed_paths=()):
    trace = Trace(Ledger(), out, config, action)
    previous = None
    def aborted(signum, _frame):
        raise InterruptedError(f"Señal {signum}")
    if threading.current_thread() is threading.main_thread():
        previous = signal.signal(signal.SIGTERM, aborted)
    token = ACTIVE.set(trace)
    try:
        trace.begin(seed_paths)
        yield trace
        for path in sorted(out.iterdir()):
            if path.is_file() and not path.name.startswith("."):
                trace.object(path.name,path.read_bytes())
        sha = trace.publish("result")
        trace.ledger.event(trace.execution,"completed",{"manifest":sha,"report_id":out.name})
    except BaseException as exc:
        state = "aborted" if isinstance(exc,(InterruptedError,KeyboardInterrupt)) else "failed"
        trace.ledger.event(trace.execution,state,{"reason":type(exc).__name__,"detail":str(exc)[:500]})
        raise
    finally:
        ACTIVE.reset(token)
        if previous is not None:
            signal.signal(signal.SIGTERM, previous)
