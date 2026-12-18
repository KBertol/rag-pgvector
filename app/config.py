import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://rag:rag@localhost:5433/rag")
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"  # 384 dims, bom em português
CORPUS_PATH = os.getenv("CORPUS_PATH", "data/artigos.jsonl")
CHUNK_SIZE = 800      # caracteres por chunk
CHUNK_OVERLAP = 120   # sobreposição entre chunks
TOP_K = 4

# --- LLM: "ollama" (local, padrão), "anthropic" (API paga) ou "none" (só recuperação) ---
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").lower()
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5")
