.PHONY: setup lint test build run smoke-test

setup:
	pip install -r requirements.txt ruff pytest-cov pyyaml

lint:
	ruff check app tests

test:
	pytest -v --cov=app --cov-report=term-missing

build:
	docker build -t wx-energy-ops:local .

run:
	uvicorn app.main:app --host 0.0.0.0 --port 8000

smoke-test:
	python -c "from fastapi.testclient import TestClient; from app.main import app; r = TestClient(app).get('/health'); assert r.status_code == 200; print('SMOKE TEST OK:', r.json())"
