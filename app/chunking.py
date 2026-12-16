def chunk_text(text: str, size: int = 800, overlap: int = 120) -> list[str]:
    """Divide o texto em pedaços de ~`size` caracteres, quebrando em limites de
    parágrafo/frase quando possível e mantendo `overlap` caracteres de contexto."""
    text = " ".join(text.split())
    if len(text) <= size:
        return [text] if text else []

    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            # tenta terminar em fim de frase dentro da segunda metade da janela
            cut = max(text.rfind(". ", start + size // 2, end), text.rfind("; ", start + size // 2, end))
            if cut != -1:
                end = cut + 1
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks
