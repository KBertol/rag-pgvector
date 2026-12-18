OLLAMA_MODEL ?= qwen2.5:3b

.PHONY: up down pull-model ingest eval test logs

up:
	docker compose up -d --build

down:
	docker compose down

pull-model:
	docker compose exec ollama ollama pull $(OLLAMA_MODEL)

ingest:
	docker compose exec api python -m app.ingest

eval:
	docker compose exec api python -m app.evaluate data/eval.jsonl 4

test:
	python -m pytest -q

logs:
	docker compose logs -f api
