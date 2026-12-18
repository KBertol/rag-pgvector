from app.config import TOP_K
from app.db import get_conn
from app.embeddings import embed_query
from app.llm import generate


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


def answer(question: str, k: int = TOP_K) -> dict:
    passages = retrieve(question, k)
    resposta, aviso = generate(question, passages)
    out = {"pergunta": question, "resposta": resposta, "fontes": passages}
    if aviso:
        out["aviso"] = aviso
    return out
