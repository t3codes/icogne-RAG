.PHONY: check test bench up up-docker
check:
	python -m ruff check src tests
	python -m mypy src
	python -m pytest -q
test:
	python -m pytest -q
bench:
	python -m icogne.cli bench
up:
	PYTHONPATH=src python -m uvicorn icogne.api:create_app \
  --factory \
  --host 127.0.0.1 \
  --port 8000 \
  --reload
up-docker:
	docker-compose up -d --build
