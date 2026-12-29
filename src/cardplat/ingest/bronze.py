"""Ingest landing → bronze (E3-S3).

Per business day: validates against the contract, tokenizes the PAN, adds metadata, deduplicates by event_id (also
across regions) and writes partitioned Parquet. Invalid records go to lake/_dlq/ with the reason. Ingesting a day
again rewrites its partition (idempotent). A watermark per source records up to which day it was ingested.
"""

from __future__ import annotations

import csv
import json
import shutil
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

from cardplat.core.paths import Paths
from cardplat.ingest import contracts as C
from cardplat.tokenvault.vault import TokenVault, mask_pan

META = [
    ("_ingested_at", pa.string()),
    ("_source", pa.string()),
    ("_contract_version", pa.string()),
    ("_run_id", pa.string()),
    ("_region", pa.string()),
]
EVENT_CONTRACTS = [
    "auth_request",
    "auth_response",
    "reversal",
    "incremental_auth",
    "ops_event",
    "statement_issued",
    "payment_received",
    "credit_line_paused",
]
FILE_INTS = {
    "txn_amount_minor",
    "billing_amount_minor",
    "interchange_fee_minor",
    "presentment_count",
    "gross_minor",
    "fees_minor",
    "net_minor",
}


def _write(table_dir: Path, rows: list[dict], schema: pa.Schema) -> int:
    """Delete and rewrite the partition: idempotent by construction."""
    if table_dir.exists():
        shutil.rmtree(table_dir)
    table_dir.mkdir(parents=True, exist_ok=True)
    tbl = pa.Table.from_pylist([{f.name: r.get(f.name) for f in schema} for r in rows], schema=schema)
    pq.write_table(tbl, table_dir / "data.parquet")
    return len(rows)


def _dlq(paths: Paths, day: str, source: str, items: list[dict]) -> None:
    d = paths.dlq / f"date={day}"
    p = d / f"{source}.jsonl"
    if not items:
        if p.exists():
            p.unlink()
        return
    d.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(i, sort_keys=True, ensure_ascii=False) + "\n" for i in items))


class Ingestor:
    def __init__(self, paths: Paths, run_id: str = "manual"):
        self.paths = paths
        self.run_id = run_id
        self.now = datetime.now(UTC).isoformat(timespec="seconds")

    # ---------------------------------------------------------------- eventos internos
    def events(self, day: str) -> dict:
        src_dir = self.paths.landing / "internal" / "events" / f"date={day}"
        # events.jsonl (authorizer) + console.jsonl / api.jsonl (operations actions that come back to the pipeline)
        files = sorted(src_dir.glob("region=*/*.jsonl")) if src_dir.exists() else []
        accepted: dict[str, list] = defaultdict(list)
        dlq, dupes, alerts = [], [], defaultdict(lambda: {"count": 0, "fields": set()})
        seen: dict[str, str] = {}
        prior = self._prior_event_ids(day)
        records = []
        for f in files:
            region = f.parent.name.split("=", 1)[1]
            for line in f.read_text().splitlines():
                records.append((region, str(f.relative_to(self.paths.home)), json.loads(line)))
        records.sort(key=lambda r: (r[2].get("event_ts", ""), r[2].get("event_id", ""), r[0]))
        for region, source, rec in records:
            eid = rec.get("event_id")
            if eid in seen or eid in prior:
                dupes.append(
                    {
                        "event_id": eid,
                        "region": region,
                        "kept_region": seen.get(eid, "prior_partition"),
                        "event_type": rec.get("event_type"),
                        "date": day,
                    }
                )
                continue
            seen[eid] = region  # dedupe before validating: an invalid duplicate does not enter the DLQ twice
            contract = C.contract_for(rec.get("event_type", ""))
            version = rec.get("schema_version", "v1")
            info = C.version_info("events", contract, version)
            if info is None:
                dlq.append(
                    {"reason": "unknown_contract", "contract": contract, "version": version, "record": rec}
                )
                continue
            if not info["accepted"]:
                errs = C.errors("events", contract, version, rec)
                dlq.append(
                    {
                        "reason": "schema_drift_incompatible",
                        "contract": contract,
                        "version": version,
                        "compatibility": info["compatibility"],
                        "detail": info.get("note"),
                        "errors": errs,
                        "record": rec,
                    }
                )
                a = alerts[(contract, version)]
                a["count"] += 1
                base = set(C.schema("events", contract, "v1")["properties"])
                a["fields"] |= set(rec) - base
                continue
            errs = C.errors("events", contract, version, rec)
            if errs:
                dlq.append(
                    {
                        "reason": "contract_violation",
                        "contract": contract,
                        "version": version,
                        "errors": errs,
                        "record": rec,
                    }
                )
                continue
            accepted[contract].append(
                {
                    **rec,
                    "_ingested_at": self.now,
                    "_source": source,
                    "_contract_version": version,
                    "_run_id": self.run_id,
                    "_region": region,
                }
            )
        counts = {}
        for contract in EVENT_CONTRACTS:
            schema = C.arrow_schema("events", contract, extra=META)
            counts[f"bronze.{contract}"] = _write(
                self.paths.bronze / "events" / contract / f"date={day}", accepted.get(contract, []), schema
            )
        _write(
            self.paths.bronze / "_dedupe" / f"date={day}",
            dupes,
            pa.schema(
                [
                    ("event_id", pa.string()),
                    ("region", pa.string()),
                    ("kept_region", pa.string()),
                    ("event_type", pa.string()),
                    ("date", pa.string()),
                ]
            ),
        )
        _dlq(self.paths, day, "events", dlq)
        self._alerts(day, alerts)
        counts["bronze.dedupe_dropped"] = len(dupes)
        counts["dlq.events"] = len(dlq)
        return counts

    def _prior_event_ids(self, day: str) -> set[str]:
        """event_ids already ingested in OTHER partitions (dedupe across days)."""
        base = self.paths.bronze / "events"
        files = [p for p in base.glob("*/date=*/data.parquet") if p.parent.name != f"date={day}"]
        if not files:
            return set()
        rows = duckdb.sql(f"select event_id from read_parquet({[str(p) for p in files]}, union_by_name=true)")
        return {r[0] for r in rows.fetchall()}

    def _alerts(self, day: str, alerts: dict) -> None:
        d = self.paths.dlq / "alerts"
        d.mkdir(parents=True, exist_ok=True)
        p = d / f"date={day}.json"
        items = [
            {
                "type": "schema_drift",
                "severity": "high",
                "contract": c,
                "version": v,
                "count": a["count"],
                "unexpected_fields": sorted(a["fields"]),
                "date": day,
                "for_agent": "Lupa",
            }
            for (c, v), a in sorted(alerts.items())
        ]
        if items:
            p.write_text(json.dumps(items, indent=2, ensure_ascii=False))
        elif p.exists():
            p.unlink()

    # ---------------------------------------------------------------- network and usdc files
    def _read_csv(self, path: Path, contract: str, vault: TokenVault | None, day: str) -> tuple[list, list]:
        ok, bad = [], []
        if not path.exists():
            return ok, bad
        for raw in csv.DictReader(path.open()):
            rec = {k: (None if v == "" else v) for k, v in raw.items()}
            for k in FILE_INTS & set(rec):
                try:
                    rec[k] = int(rec[k])
                except (TypeError, ValueError):
                    pass
            errs = C.errors("files", contract, "v1", rec)
            if "pan" in rec:
                if errs:
                    rec["pan"] = mask_pan(rec["pan"] or "")  # never a PAN in the DLQ
                else:
                    rec.update(vault.tokenize(rec.pop("pan"), rec.get("card_id")))
            if errs:
                bad.append(
                    {"reason": "contract_violation", "contract": contract, "errors": errs, "record": rec}
                )
                continue
            ok.append(
                {
                    **rec,
                    "_ingested_at": self.now,
                    "_source": str(path.relative_to(self.paths.home)),
                    "_contract_version": "v1",
                    "_run_id": self.run_id,
                    "_region": "network",
                }
            )
        return ok, bad

    def network(self, day: str) -> dict:
        net = self.paths.landing / "network"
        vault = TokenVault(self.paths.state / "vault.db")
        tok = [("pan_token", pa.string()), ("bin", pa.string()), ("last4", pa.string())]
        counts = {}
        try:
            iss = net / f"card_issuance_{day}.csv"
            if iss.exists():
                ok, bad = self._read_csv(iss, "card_issuance", vault, day)
                counts["bronze.card_tokens"] = _write(
                    self.paths.bronze / "card_tokens" / f"date={day}",
                    ok,
                    C.arrow_schema("files", "card_issuance", drop=("pan",), extra=tok + META),
                )
                _dlq(self.paths, day, "card_issuance", bad)
            ok, bad = self._read_csv(net / f"presentments_{day}.csv", "presentment", vault, day)
            counts["bronze.presentments"] = _write(
                self.paths.bronze / "presentments" / f"date={day}",
                ok,
                C.arrow_schema("files", "presentment", drop=("pan",), extra=tok + META),
            )
            _dlq(self.paths, day, "presentments", bad)
            ok, bad = self._read_csv(net / f"settlement_{day}.csv", "settlement", None, day)
            counts["bronze.settlements"] = _write(
                self.paths.bronze / "settlements" / f"date={day}",
                ok,
                C.arrow_schema("files", "settlement", extra=META),
            )
            _dlq(self.paths, day, "settlements", bad)
        finally:
            vault.close()
        usdc = self.paths.landing / "usdc" / f"date={day}" / "transfers.jsonl"
        ok, bad = [], []
        if usdc.exists():
            for line in usdc.read_text().splitlines():
                rec = json.loads(line)
                errs = C.errors("files", "usdc_transfer", "v1", rec)
                if errs:
                    bad.append({"reason": "contract_violation", "errors": errs, "record": rec})
                else:
                    ok.append(
                        {
                            **rec,
                            "_ingested_at": self.now,
                            "_source": str(usdc.relative_to(self.paths.home)),
                            "_contract_version": "v1",
                            "_run_id": self.run_id,
                            "_region": "onchain",
                        }
                    )
        counts["bronze.usdc_transfers"] = _write(
            self.paths.bronze / "usdc_transfers" / f"date={day}",
            ok,
            C.arrow_schema("files", "usdc_transfer", extra=META),
        )
        _dlq(self.paths, day, "usdc", bad)
        return counts

    # ---------------------------------------------------------------- entity and reference snapshots
    def snapshots(self) -> dict:
        counts = {}
        ent = self.paths.landing / "internal" / "entities"
        for name in ("users", "accounts", "cards", "merchants"):
            rows = [json.loads(x) for x in (ent / f"{name}.jsonl").read_text().splitlines()]
            tbl = pa.Table.from_pylist(rows)
            d = self.paths.bronze / "entities" / name
            shutil.rmtree(d, ignore_errors=True)
            d.mkdir(parents=True)
            pq.write_table(tbl, d / "data.parquet")
            counts[f"bronze.{name}"] = len(rows)
        ref = self.paths.landing / "reference"
        for name in ("fx_rates", "inflation_index"):
            d = self.paths.bronze / "reference" / name
            shutil.rmtree(d, ignore_errors=True)
            d.mkdir(parents=True)
            duckdb.sql(
                f"copy (select * from read_csv_auto('{ref / (name + '.csv')}')) to '{d / 'data.parquet'}' "
                "(format parquet)"
            )
        progs = json.loads((ref / "programs.json").read_text())
        d = self.paths.bronze / "reference" / "programs"
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        pq.write_table(
            pa.Table.from_pylist([{**p, "conflicts": ",".join(p["conflicts"])} for p in progs.values()]),
            d / "data.parquet",
        )
        counts["bronze.programs"] = len(progs)
        return counts

    def credit_positions(self, day: str) -> dict:
        src = self.paths.landing / "internal" / "credit" / f"date={day}" / "positions.jsonl"
        ok, bad = [], []
        if src.exists():
            for line in src.read_text().splitlines():
                rec = json.loads(line)
                errs = C.errors("files", "credit_position", "v1", rec)
                if errs:
                    bad.append({"reason": "contract_violation", "errors": errs, "record": rec})
                else:
                    ok.append(
                        {
                            **rec,
                            "_ingested_at": self.now,
                            "_source": str(src.relative_to(self.paths.home)),
                            "_contract_version": "v1",
                            "_run_id": self.run_id,
                            "_region": "credit-engine",
                        }
                    )
        _dlq(self.paths, day, "credit_positions", bad)
        return {
            "bronze.credit_positions": _write(
                self.paths.bronze / "credit_positions" / f"date={day}",
                ok,
                C.arrow_schema("files", "credit_position", extra=META),
            )
        }

    def day(self, day: str) -> dict:
        counts = self.events(day)
        counts.update(self.network(day))
        counts.update(self.credit_positions(day))
        self._watermark(day)
        return counts

    def _watermark(self, day: str) -> None:
        p = self.paths.state / "ingest_watermark.json"
        wm = json.loads(p.read_text()) if p.exists() else {}
        wm["last_day"] = max(wm.get("last_day", ""), day)
        wm.setdefault("days", [])
        if day not in wm["days"]:
            wm["days"] = sorted([*wm["days"], day])
        p.write_text(json.dumps(wm, indent=2))


def landing_days(paths: Paths) -> list[str]:
    cfg = json.loads((paths.landing / "reference" / "synth_config.json").read_text())
    from cardplat.cli import daterange

    return daterange(cfg["start"], cfg["horizon"])
