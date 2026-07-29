from embedding.embedder import Embedder


def build_embeddings(
    chunks,
    model_path
):

    embedder = Embedder(model_path)

    texts = [
        chunk.text
        for chunk in chunks
    ]

    vectors = embedder.encode(
        texts
    )

    return vectors