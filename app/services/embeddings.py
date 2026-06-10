from sentence_transformers import SentenceTransformer
from threading import Lock
from app.core.config import settings
import numpy as np

_model = None
_lock = Lock()


def get_model():
    global _model
    if _model is None:
        with _lock:
            if _model is None:
                _model = SentenceTransformer(settings.sentence_transformer_model)
    return _model


def embed_texts(texts):
    model = get_model()
    embeddings = model.encode(texts, convert_to_numpy=True)
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return embeddings / norms
