IMAGE ?= taskflow-api:local

.PHONY: test lint up down scan

lint:
	ruff check .

test: lint
	pytest -v

up:
	docker compose up -d --build

down:
	docker compose down

scan:
	trivy image --severity HIGH,CRITICAL $(IMAGE)
