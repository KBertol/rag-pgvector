import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://rag:rag@localhost:5433/rag")
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"  # 384 dims, bom em português
LLM_MODEL = os.getenv("LLM_MODEL", "claude-sonnet-5-5")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
CORPUS_PATH = os.getenv("CORPUS_PATH", "data/artigos.jsonl")
CHUNK_SIZE = 800      # caracteres por chunk
CHUNK_OVERLAP = 120   # sobreposição entre chunks
TOP_K = 4
