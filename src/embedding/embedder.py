from sentence_transformers import SentenceTransformer


class Embedder:

    def __init__(
        self,
        model_path
    ):
        self.model = SentenceTransformer(
            model_path
        )


    def encode(self, texts):

        return self.model.encode(
            texts,
            normalize_embeddings=True
        )