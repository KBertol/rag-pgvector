from app.chunking import chunk_text


def test_texto_curto_vira_um_chunk():
    assert chunk_text("Art. 1º Esta lei dispõe sobre dados.") == ["Art. 1º Esta lei dispõe sobre dados."]


def test_texto_vazio():
    assert chunk_text("   ") == []


def test_texto_longo_respeita_tamanho_e_sobreposicao():
    texto = ("Esta é uma frase de teste. " * 200).strip()
    chunks = chunk_text(texto, size=300, overlap=50)
    assert len(chunks) > 1
    assert all(len(c) <= 300 for c in chunks)
