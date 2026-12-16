CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS chunks (
    id        SERIAL PRIMARY KEY,
    doc_id    TEXT NOT NULL,
    titulo    TEXT,
    fonte     TEXT,
    conteudo  TEXT NOT NULL,
    embedding vector(384) NOT NULL
);

-- índice aproximado (HNSW) para busca por similaridade de cosseno
CREATE INDEX IF NOT EXISTS chunks_embedding_idx
    ON chunks USING hnsw (embedding vector_cosine_ops);
