.PHONY: setup run watch format lint db-up db-down db-reset db-psql

db-up:
	docker compose up -d

db-down:
	docker compose down

db-reset:
	docker compose down -v
	docker compose up -d

db-psql:
	docker compose exec db psql -U cinefan cinefan

setup:
	python3 -m venv .venv
	.venv/bin/pip install -r requirements.txt

run:
	.venv/bin/python main.py

watch:
	.venv/bin/flask --app main run --debug

format:
	.venv/bin/ruff format .
	.venv/bin/djlint templates/ --reformat

lint:
	.venv/bin/ruff check .
	.venv/bin/djlint templates/ --lint
