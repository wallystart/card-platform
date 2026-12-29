# Entrada única del proyecto. Todo pasa por acá.
SHELL := /bin/bash
unexport VIRTUAL_ENV
UV ?= uv
PY := $(UV) run python
SEED ?= 42
START ?= 2026-12-01
DAYS ?= 7
USERS ?= 2000

.PHONY: setup test lint run verify demo clean playbooks replay day generate week board api receiver console catalog impact domains gilbert-deploy gilbert-sync demo-stop gilbert-cron-on gilbert-cron-off gilbert-airflow gilbert-airflow-stop

setup:
	$(UV) sync --extra iceberg

test:
	$(UV) run pytest

lint:
	$(UV) run ruff check src tests scripts
	$(UV) run ruff format --check src tests scripts

run:
	$(PY) -m cardplat.cli run --seed $(SEED) --start $(START) --days $(DAYS) --users $(USERS)

verify:
	$(PY) -m cardplat.verifier.cli

demo:
	$(PY) -m cardplat.demo

clean:
	rm -rf lake state runs/run-* .pytest_cache

playbooks:
	$(PY) -m cardplat.playbooks.cli $(DAYS)

replay:
	@test -n "$(DAY)" || (echo "uso: make replay DAY=YYYY-MM-DD" && exit 1)
	$(PY) -m cardplat.cli replay --day $(DAY)

day:
	@test -n "$(DAY)" || (echo "uso: make day DAY=YYYY-MM-DD" && exit 1)
	$(PY) -m cardplat.agents.day --day $(DAY)

generate:
	$(PY) -c "from cardplat.core.paths import get_paths; from cardplat.synth.generator import generate; import shutil, json; p=get_paths().ensure(); [shutil.rmtree(p.lake/s, ignore_errors=True) for s in ('landing','_truth')]; print(json.dumps(generate(p.lake, seed=$(SEED), start='$(START)', days=$(DAYS), users=$(USERS))))"

week:
	$(PY) -m cardplat.agents.day --full-last

board:
	$(UV) run streamlit run apps/board/app.py --server.port 8501 --server.headless true

api:
	CARDPLAT_HOME=$(CURDIR) $(UV) run uvicorn cardplat.api.app:app --port 8600

receiver:
	$(UV) run uvicorn cardplat.api.receiver:app --port 8601

console:
	$(UV) run streamlit run apps/console/app.py --server.port 8502 --server.headless true

catalog:
	$(PY) -m cardplat.catalog.cli build

impact:
	@test -n "$(COL)" || (echo "uso: make impact COL=silver.transactions.billing_amount_minor" && exit 1)
	$(PY) -m cardplat.catalog.cli impact $(COL)

domains:
	$(PY) -m cardplat.platform.domains
	$(PY) -c "from cardplat.core.paths import get_paths; from cardplat.platform.domains import load_manifests; from cardplat.transform import build; r=build(get_paths(), ' '.join(m.name for m in load_manifests())); print('dbt dominios:', r['success'])"

GILBERT ?= gilbert
GILBERT_APP ?= card-platform/app
GILBERT_AIRFLOW ?= card-platform/airflow
CRON_LINE = */10 * * * * $$HOME/$(GILBERT_APP)/scripts/gilbert_day.sh >> $$HOME/$(GILBERT_APP)/runs/gilbert_cron.log 2>&1 \# card-platform
gilbert-deploy:  # copia el código (sin datos) a Gilbert, instala deps y genera datos si no hay. No toca el scheduler.
	rsync -az --delete --exclude .venv --exclude lake --exclude state --exclude 'runs/run-*' --exclude 'runs/days' \
	  --exclude 'runs/verify' --exclude 'runs/replay-*' --exclude 'runs/gilbert_*' --exclude '.git' \
	  --exclude '__pycache__' ./ $(GILBERT):$(GILBERT_APP)/
	ssh $(GILBERT) 'cd $(GILBERT_APP) && export PATH=$$HOME/.local/bin:$$PATH && uv sync -q && mkdir -p state runs && \
	  ( [ -f lake/landing/reference/synth_config.json ] || uv run python -c "from cardplat.core.paths import get_paths; from cardplat.synth.generator import generate; generate(get_paths().ensure().lake, seed=$(SEED), start=\"$(START)\", days=$(DAYS), users=$(USERS))" )'

gilbert-cron-on:  # vuelve al cron (E10-S1). Antes: make gilbert-airflow-stop, para no procesar dos veces el mismo día
	ssh $(GILBERT) '( crontab -l 2>/dev/null | grep -v "# card-platform" ; echo "$(CRON_LINE)" ) | crontab - && crontab -l | grep card-platform'

gilbert-cron-off:  # comenta la línea del cron (no la borra) para que Airflow sea el único scheduler
	ssh $(GILBERT) 'crontab -l | sed -E "s|^([^#].*# card-platform)$$|#\1|" | crontab - && crontab -l | grep card-platform'

gilbert-airflow:  # Airflow 3 (LocalExecutor) en Gilbert y apaga el cron. Ver docs/GILBERT.md
	rsync -az infra/gilbert/airflow/ $(GILBERT):$(GILBERT_AIRFLOW)/
	ssh $(GILBERT) 'cd $(GILBERT_AIRFLOW) && mkdir -p logs auth cardplat && ( [ -f .env ] || ( cp env.example .env && \
	  sed -i "s|^AIRFLOW__API_AUTH__JWT_SECRET=.*|AIRFLOW__API_AUTH__JWT_SECRET=$$(openssl rand -hex 32)|; s|^AIRFLOW__CORE__FERNET_KEY=.*|AIRFLOW__CORE__FERNET_KEY=$$(openssl rand -base64 32 | tr "+/" "-_")|" .env && \
	  chmod 600 .env ) ) && docker compose up -d --build'
	$(MAKE) gilbert-cron-off

gilbert-airflow-stop:  # baja Airflow (los volúmenes y el historial quedan)
	ssh $(GILBERT) 'cd $(GILBERT_AIRFLOW) && docker compose down'

gilbert-sync:  # trae runs/ y el ledger de Gilbert
	mkdir -p runs/gilbert state/gilbert
	rsync -az $(GILBERT):$(GILBERT_APP)/runs/ runs/gilbert/
	rsync -az $(GILBERT):$(GILBERT_APP)/state/agents.db state/gilbert/agents.db

demo-stop:
	$(PY) -m cardplat.demo --stop
