from functools import lru_cache

import numpy as np
from fastembed import TextEmbedding

from app.config import EMBEDDING_MODEL


@lru_cache(maxsize=1)
def _model() -> TextEmbedding:
    return TextEmbedding(model_name=EMBEDDING_MODEL)


def embed_texts(texts: list[str]) -> list[np.ndarray]:
    return [np.asarray(v, dtype=np.float32) for v in _model().embed(texts)]


def embed_query(text: str) -> np.ndarray:
    return embed_texts([text])[0]
