.PHONY: up down ingest test eval logs

up:
	docker compose up -d --build

down:
	docker compose down

ingest:
	docker compose exec api python -m app.ingest

eval:
	docker compose exec api python -m app.evaluate data/eval.jsonl 4

test:
	python -m pytest -q

logs:
	docker compose logs -f api
