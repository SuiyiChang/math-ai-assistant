from embedding.embedder import Embedder
from vectorstore.faiss_store import FaissStore


def build_index(
    chunks,
    model_path
):

    embedder = Embedder(model_path)

    texts = [
        chunk.text
        for chunk in chunks
    ]

    vectors = embedder.encode(texts)


    store = FaissStore(
        vectors.shape[1]
    )

    store.add(
        vectors
    )


    return store