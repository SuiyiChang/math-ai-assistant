from vectorstore.faiss_store import FaissStore
from vectorstore.metadata import save_metadata
from embedding.embedder import Embedder


def build_index(
    chunks,
    config: dict
):
    
    model_path=config["models"]["embedding"]
    index_path=config["paths"]["index"]
    metadata_path=config["paths"]["metadata"]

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


    store.save(
        index_path
    )

    print(
        f"Index size: {store.index.ntotal}"
    )
        

    save_metadata(
        chunks,
        metadata_path
    )