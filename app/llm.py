import json
import urllib.request

from app import config
from app.prompt import SYSTEM_PROMPT, build_user_message


def _ollama(question: str, passages: list[dict]) -> str:
    payload = {
        "model": config.OLLAMA_MODEL,
        "stream": False,
        "options": {"temperature": 0.2},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_message(question, passages)},
        ],
    }
    req = urllib.request.Request(
        f"{config.OLLAMA_URL}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=300) as resp:  # em CPU a 1ª resposta pode demorar
        return json.loads(resp.read())["message"]["content"].strip()


def _anthropic(question: str, passages: list[dict]) -> str:
    import anthropic  # importado só se esse provedor for usado

    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    msg = client.messages.create(
        model=config.ANTHROPIC_MODEL,
        max_tokens=800,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": build_user_message(question, passages)}],
    )
    return msg.content[0].text


def generate(question: str, passages: list[dict]) -> tuple[str | None, str | None]:
    """Devolve (resposta, aviso). Se a geração falhar, a API segue devolvendo os trechos."""
    provider = config.LLM_PROVIDER
    if provider == "none":
        return None, None
    try:
        if provider == "ollama":
            return _ollama(question, passages), None
        if provider == "anthropic":
            if not config.ANTHROPIC_API_KEY:
                return None, "ANTHROPIC_API_KEY não definida."
            return _anthropic(question, passages), None
        return None, f"LLM_PROVIDER inválido: {provider!r} (use ollama, anthropic ou none)."
    except Exception as exc:  # noqa: BLE001 - queremos degradar para só-recuperação
        return None, f"Não foi possível gerar a resposta ({provider}): {exc}"
