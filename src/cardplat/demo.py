"""make demo (E12-S1): from scratch → playbooks → data → agentic week → domain + catalog → console → Juez
(PASS + one FAIL on purpose) → API, console and dashboards up. Target < 10 min locally, small scale."""

from __future__ import annotations

import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path

from cardplat.core.paths import REPO, get_paths, relativize

SERVICES = {
    "api": ["uvicorn", "cardplat.api.app:app", "--port", "8600"],
    "receiver": ["uvicorn", "cardplat.api.receiver:app", "--port", "8601"],
    "board": ["streamlit", "run", "apps/board/app.py", "--server.port", "8501", "--server.headless", "true"],
    "console": [
        "streamlit",
        "run",
        "apps/console/app.py",
        "--server.port",
        "8502",
        "--server.headless",
        "true",
    ],
}


def sh(*args, check=True, env=None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, *args],
        cwd=REPO,
        check=check,
        capture_output=True,
        text=True,
        env={**os.environ, **(env or {})},
    )


def backfill_build_log(paths) -> int:
    """Records the build work (Claude Code subagents) in the ledger, from the commits."""
    log = subprocess.run(
        ["git", "log", "--reverse", "--format=%h|%s"], cwd=REPO, capture_output=True, text=True
    ).stdout
    n = 0
    for line in log.splitlines():
        sha, subj = line.split("|", 1)
        story = subj.split(":", 1)[0].strip()
        if not story.startswith("E"):
            continue
        sh(
            "scripts/ledger.py",
            "--home",
            str(paths.home),
            "log",
            "--agent",
            "forja-builder",
            "--story",
            story,
            "--kind",
            "build",
            "--status",
            "done",
            "--artifact",
            f"commit:{sha}",
            "--note",
            subj[:120],
        )
        n += 1
    for rep in sorted((REPO / "runs" / "evidence").glob("verify_*.md")):
        sh(
            "scripts/ledger.py",
            "--home",
            str(paths.home),
            "log",
            "--agent",
            "juez-verifier",
            "--story",
            rep.stem.removeprefix("verify_"),
            "--kind",
            "verify",
            "--status",
            "done",
            "--artifact",
            f"file:{rep.relative_to(REPO)}",
        )
        n += 1
    return n


def provoke_fail(paths) -> dict:
    """FAIL on purpose: in a copy, delete a settlement shortfall exception → V2 must fail."""
    import duckdb
    import pyarrow.parquet as pq

    with tempfile.TemporaryDirectory(prefix="demo-fail-") as tmp:
        dst = Path(tmp) / "h"
        shutil.copytree(paths.home / "lake", dst / "lake", ignore=shutil.ignore_patterns("landing"))
        shutil.copytree(paths.home / "lake" / "landing" / "reference", dst / "lake" / "landing" / "reference")
        p = dst / "lake" / "recon" / "recon_exceptions.parquet"
        tbl = duckdb.sql(
            f"select * from read_parquet('{p}') where type <> 'SETTLEMENT_SHORT'"
        ).to_arrow_table()
        pq.write_table(tbl, p)
        (dst / "runs").mkdir()
        r = sh("-m", "cardplat.verifier.cli", "--home", str(dst), "--quick", "--only", "V2", check=False)
        rep = (dst / "runs" / "verify" / "latest.md").read_text()
    out = paths.runs / "verify" / "demo_fail_provocado.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        "# FAIL provocado a propósito\n\nSe borraron las excepciones SETTLEMENT_SHORT de una copia del lake: "
        "la plata deja de cerrar y el Juez lo detecta.\n\n" + rep
    )
    return {"exit_code": r.returncode, "report": str(out)}


def start_services(paths) -> dict:
    pids = {}
    logdir = paths.state / "demo_logs"
    logdir.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "CARDPLAT_HOME": str(paths.home), "CARDPLAT_WEBHOOK_SECRET": "demo-secret"}
    for name, cmd in SERVICES.items():
        f = (logdir / f"{name}.log").open("w")
        p = subprocess.Popen(
            [sys.executable, "-m", *cmd],
            cwd=REPO,
            env=env,
            stdout=f,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        pids[name] = p.pid
    (paths.state / "demo_pids.json").write_text(json.dumps(pids))
    return pids


def stop_services(paths) -> list[str]:
    f = paths.state / "demo_pids.json"
    if not f.exists():
        return []
    stopped = []
    for name, pid in json.loads(f.read_text()).items():
        try:
            os.killpg(pid, signal.SIGTERM)
            stopped.append(name)
        except ProcessLookupError:
            pass
    f.unlink()
    return stopped


def main(argv=None) -> int:
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--no-services", action="store_true")
    ap.add_argument("--stop", action="store_true")
    ap.add_argument("--users", type=int, default=2000)
    a = ap.parse_args(argv)
    paths = get_paths()
    if a.stop:
        print("detenidos:", stop_services(paths))
        return 0
    stop_services(paths)
    t0 = time.perf_counter()
    steps: list[tuple[str, float, str]] = []

    def step(name, fn):
        s = time.perf_counter()
        info = fn()
        steps.append(
            (
                name,
                time.perf_counter() - s,
                info if isinstance(info, str) else json.dumps(info, ensure_ascii=False),
            )
        )
        print(f"✓ {name} ({time.perf_counter() - s:.1f}s) {steps[-1][2][:140]}", flush=True)
        return info

    for d in ("lake", "state", "runs/days"):
        shutil.rmtree(paths.home / d, ignore_errors=True)
    paths.ensure()

    def playbooks():
        sh("-m", "cardplat.playbooks.cli")
        conf = json.loads((REPO / "playbooks/resolved/conflicts.json").read_text())
        blocks = {k: [c["code"] for c in v if c["severity"] == "block"] for k, v in conf.items()}
        return f"AR: {blocks['QuickBite_AR']} · CO: {blocks['QuickBite_CO']}"

    step("1. playbooks de QuickBite (conflictos por mercado)", playbooks)
    step(
        "2. datos sintéticos con verdad",
        lambda: sh(
            "-c",
            "from cardplat.core.paths import get_paths; "
            "from cardplat.synth.generator import generate; import json; "
            f"print(json.dumps(generate(get_paths().lake, seed=42, start='2026-12-01', days=7, users={a.users})))",
        ).stdout.strip(),
    )
    step(
        "3. semana agéntica (horizonte completo, Juez cada día)",
        lambda: sh("-m", "cardplat.agents.day", "--full-last", check=False).stdout.strip().splitlines()[-1],
    )
    step(
        "4. dominio fraude por manifiesto",
        lambda: (
            sh("-m", "cardplat.platform.domains").returncode == 0
            and sh(
                "-c",
                "from cardplat.core.paths import get_paths; from cardplat.transform import build; "
                "print(build(get_paths(), 'fraude')['success'])",
            ).stdout.strip()
        ),
    )
    step("5. catálogo + impacto", lambda: sh("-m", "cardplat.catalog.cli", "build").stdout.strip())

    def om():
        r = sh("-m", "cardplat.catalog.openmetadata", check=False)
        return (
            "OpenMetadata cargado"
            if r.returncode == 0
            else "OpenMetadata no accesible (catálogo propio activo)"
        )

    step("6. OpenMetadata (si hay túnel a Gilbert)", om)
    step(
        "7. bitácora de construcción en el ledger",
        lambda: f"{backfill_build_log(paths)} tareas de construcción",
    )

    def console_block():
        from cardplat.api.service import OpsService

        r = OpsService(paths).set_card_status("C000010", "blocked", "fraud", "operador.demo")
        sh("-m", "cardplat.cli", "replay", "--day", r["business_date"])
        absorbed = OpsService(paths).overrides_absorbed()
        return f"C000010 bloqueada desde consola → día {r['business_date']} → silver ({absorbed} absorbido)"

    step("8. bloqueo desde la consola llega al lake", console_block)
    step(
        "9. Juez completo",
        lambda: sh("-m", "cardplat.verifier.cli", check=False).stdout.strip().splitlines()[-1],
    )
    step("10. FAIL provocado a propósito", lambda: provoke_fail(paths))
    if not a.no_services:
        step("11. servicios", lambda: start_services(paths))
    total = time.perf_counter() - t0
    out = paths.runs / "demo"
    out.mkdir(parents=True, exist_ok=True)
    md = [
        f"# Demo — {datetime.now(UTC).isoformat(timespec='seconds')}",
        "",
        f"Duración total: **{total:.0f} s**",
        "",
        "| paso | segundos | resultado |",
        "|---|---|---|",
    ]
    md += [f"| {n} | {s:.1f} | {i[:160].replace('|', '/')} |" for n, s, i in steps]
    md += [
        "",
        "Servicios: API http://127.0.0.1:8600/docs · tablero http://127.0.0.1:8501 · consola "
        "http://127.0.0.1:8502 · receptor webhooks http://127.0.0.1:8601/received",
        "",
        "Reporte del Juez: `runs/verify/latest.md` · FAIL provocado: `runs/verify/demo_fail_provocado.md`",
        "Para detener: `make demo-stop`",
    ]
    md = relativize("\n".join(md), paths.home).splitlines()
    (out / "demo.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[-5:]))
    print(f"\nDEMO lista en {total:.0f}s → runs/demo/demo.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
