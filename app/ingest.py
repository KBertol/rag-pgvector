"""Lê o corpus (JSONL), gera chunks + embeddings e grava no pgvector.

Uso:  python -m app.ingest
Formato esperado de cada linha do JSONL (ajuste FIELD_MAP se o seu for diferente):
  {"id": "lgpd-art-1", "titulo": "LGPD - Art. 1º", "fonte": "Lei 13.709/2018", "texto": "..."}
"""
import json

from app.chunking import chunk_text
from app.config import CHUNK_OVERLAP, CHUNK_SIZE, CORPUS_PATH
from app.db import get_conn
from app.embeddings import embed_texts

FIELD_MAP = {"id": "id", "titulo": "titulo", "fonte": "fonte", "texto": "texto"}


def load_corpus(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def main() -> None:
    docs = load_corpus(CORPUS_PATH)
    rows = []
    for i, d in enumerate(docs):
        doc_id = str(d.get(FIELD_MAP["id"], i))
        for piece in chunk_text(d[FIELD_MAP["texto"]], CHUNK_SIZE, CHUNK_OVERLAP):
            rows.append((doc_id, d.get(FIELD_MAP["titulo"]), d.get(FIELD_MAP["fonte"]), piece))

    print(f"{len(docs)} documentos -> {len(rows)} chunks. Gerando embeddings...")
    vectors = embed_texts([r[3] for r in rows])

    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("TRUNCATE chunks RESTART IDENTITY")  # reingestão idempotente
        cur.executemany(
            "INSERT INTO chunks (doc_id, titulo, fonte, conteudo, embedding) VALUES (%s, %s, %s, %s, %s)",
            [(*r, v) for r, v in zip(rows, vectors)],
        )
    print("Ingestão concluída.")


if __name__ == "__main__":
    main()
