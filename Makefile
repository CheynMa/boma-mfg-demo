.PHONY: check test run-local generate-data

check:
	ruff check src tools tests fabric
	python -m pytest -q

test:
	python -m pytest -q

generate-data:
	python tools/generate_data.py

run-local:
	python tools/run_local.py
