from app.prompt import build_context, build_user_message

PASSAGES = [
    {"titulo": "LGPD - Art. 1º", "conteudo": "Esta Lei dispõe sobre o tratamento de dados pessoais."},
    {"titulo": "LGPD - Art. 2º", "conteudo": "A disciplina da proteção de dados tem como fundamentos o respeito à privacidade."},
]


def test_contexto_numera_os_trechos():
    ctx = build_context(PASSAGES)
    assert ctx.startswith("[1] (LGPD - Art. 1º)")
    assert "[2] (LGPD - Art. 2º)" in ctx


def test_mensagem_contem_contexto_e_pergunta():
    msg = build_user_message("O que é a LGPD?", PASSAGES)
    assert "<contexto>" in msg and "</contexto>" in msg
    assert msg.endswith("Pergunta: O que é a LGPD?")
