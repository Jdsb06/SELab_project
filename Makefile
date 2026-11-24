PYTHON ?= python3.12
VENV ?= .venv
PY := $(VENV)/bin/python
HELP_ARGS ?=

.PHONY: setup lint type test cov run build check help-new

setup:
	$(PYTHON) -m venv $(VENV)
	$(PY) -m pip install --upgrade -r requirements-bootstrap.txt
	$(PY) -m pip install -e '.[dev]'

lint:
	$(PY) -m tools.check_domain_money
	$(PY) -m ruff check .
	$(PY) -m ruff format --check .

type:
	$(PY) -m mypy app tests tools scripts

test:
	$(PY) -m pytest

cov:
	$(PY) -m pytest --cov --cov-report=term-missing --cov-report=xml --junitxml=dist/tests.xml

run:
	$(PY) -m uvicorn app.main:app --host 127.0.0.1 --port 8000

build:
	$(PY) -m build --wheel

check: lint type cov

help-new:
	$(PY) -m tools.new_help $(HELP_ARGS)
