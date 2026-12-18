from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app import rag
from app.embeddings import embed_query


@asynccontextmanager
async def lifespan(_: FastAPI):
    embed_query("aquecimento")  # carrega o modelo de embeddings uma vez, na subida
    yield


app = FastAPI(
    title="RAG com pgvector",
    description="Perguntas e respostas sobre legislação (LGPD e Marco Civil) com busca vetorial no PostgreSQL.",
    version="0.3.0",
    lifespan=lifespan,
)


class Pergunta(BaseModel):
    pergunta: str = Field(min_length=3, examples=["Quais são os direitos do titular de dados?"])
    k: int = Field(default=4, ge=1, le=10, description="quantidade de trechos recuperados")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/search")
def search(body: Pergunta) -> list[dict]:
    """Só recuperação: devolve os trechos mais similares, sem LLM."""
    return rag.retrieve(body.pergunta, body.k)


@app.post("/ask")
def ask(body: Pergunta) -> dict:
    """RAG completo: recupera os trechos e gera a resposta citando as fontes."""
    return rag.answer(body.pergunta, body.k)
