"""Avalia a qualidade da recuperação (sem LLM).

Uso:  python -m app.evaluate [data/eval.jsonl] [k]
Cada linha do arquivo:  {"pergunta": "...", "doc_ids": ["lgpd-art-18"]}
Métricas:
  hit@k  = fração de perguntas em que algum documento esperado aparece nos k primeiros trechos
  MRR    = média de 1/posição do primeiro trecho correto (0 se não aparecer)
"""
import json
import sys

from app.rag import retrieve


def evaluate(path: str, k: int) -> dict:
    with open(path, encoding="utf-8") as f:
        casos = [json.loads(line) for line in f if line.strip()]

    hits, rr = 0, 0.0
    for caso in casos:
        esperados = set(caso["doc_ids"])
        ids = [p["doc_id"] for p in retrieve(caso["pergunta"], k)]
        pos = next((i for i, d in enumerate(ids, start=1) if d in esperados), None)
        if pos:
            hits += 1
            rr += 1 / pos
    n = len(casos)
    return {"perguntas": n, f"hit@{k}": round(hits / n, 3), "mrr": round(rr / n, 3)}


if __name__ == "__main__":
    caminho = sys.argv[1] if len(sys.argv) > 1 else "data/eval.jsonl"
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    print(json.dumps(evaluate(caminho, k), ensure_ascii=False, indent=2))
