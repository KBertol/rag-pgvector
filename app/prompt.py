SYSTEM_PROMPT = (
    "Você responde perguntas usando APENAS os trechos fornecidos em <contexto>. "
    "Se a resposta não estiver nos trechos, diga que não encontrou. "
    "Cite as fontes pelo número do trecho, por exemplo [1]. Responda em português, de forma objetiva."
)


def build_context(passages: list[dict]) -> str:
    return "\n\n".join(f"[{i}] ({p['titulo']}) {p['conteudo']}" for i, p in enumerate(passages, start=1))


def build_user_message(question: str, passages: list[dict]) -> str:
    return f"<contexto>\n{build_context(passages)}\n</contexto>\n\nPergunta: {question}"
