import anthropic

from app.config import ANTHROPIC_API_KEY, LLM_MODEL, TOP_K
from app.db import get_conn
from app.embeddings import embed_query

SYSTEM_PROMPT = (
    "Você responde perguntas usando APENAS os trechos fornecidos em <contexto>. "
    "Se a resposta não estiver nos trechos, diga que não encontrou. "
    "Cite as fontes pelo número do trecho, por exemplo [1]. Responda em português, de forma objetiva."
)


def retrieve(question: str, k: int = TOP_K) -> list[dict]:
    qvec = embed_query(question)
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT doc_id, titulo, fonte, conteudo, 1 - (embedding <=> %s) AS similaridade
            FROM chunks
            ORDER BY embedding <=> %s
            LIMIT %s
            """,
            (qvec, qvec, k),
        )
        return [
            {"doc_id": d, "titulo": t, "fonte": f, "conteudo": c, "similaridade": round(float(s), 4)}
            for d, t, f, c, s in cur.fetchall()
        ]


def generate(question: str, passages: list[dict]) -> str | None:
    if not ANTHROPIC_API_KEY:
        return None  # modo só-busca
    context = "\n\n".join(
        f"[{i}] ({p['titulo']}) {p['conteudo']}" for i, p in enumerate(passages, start=1)
    )
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    msg = client.messages.create(
        model=LLM_MODEL,
        max_tokens=800,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"<contexto>\n{context}\n</contexto>\n\nPergunta: {question}"}],
    )
    return msg.content[0].text


def answer(question: str, k: int = TOP_K) -> dict:
    passages = retrieve(question, k)
    return {"pergunta": question, "resposta": generate(question, passages), "fontes": passages}
