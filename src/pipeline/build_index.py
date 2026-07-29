from vectorstore.faiss_store import FaissStore
from vectorstore.metadata import save_metadata
from embedding.embedder import Embedder


def build_index(
    chunks,
    model_path
):

    embedder = Embedder(
        model_path
    )

    texts = [
        chunk.text
        for chunk in chunks
    ]

    vectors = embedder.encode(
        texts
    )


    store = FaissStore(
        vectors.shape[1]
    )

    store.add(
        vectors
    )


    save_metadata(
        chunks,
        "data/processed/metadata.json"
    )


    return store