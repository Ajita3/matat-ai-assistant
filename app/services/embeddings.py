
from fastembed import TextEmbedding

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

_model = None


def get_embedding_model():
    global _model

    if _model is None:
        _model = TextEmbedding(model_name=MODEL_NAME)

    return _model


def embed_texts(texts):
    """
    Convert a list of document texts into numerical vectors.
    """
    model = get_embedding_model()

    embeddings = model.embed(texts)

    return [vector.tolist() for vector in embeddings]


def embed_query(query):
    """
    Convert a user's question into a numerical vector.
    """
    return embed_texts([query])[0]
