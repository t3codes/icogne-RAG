.PHONY: check test bench up
check:
	python -m ruff check src tests
	python -m mypy src
	python -m pytest -q
test:
	python -m pytest -q
bench:
	python -m icogne.cli bench
up:
	uvicorn icogne.api:create_app --factory --reload
