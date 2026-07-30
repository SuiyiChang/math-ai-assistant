import json
import numpy as np
from embedding.embedder import Embedder
from vectorstore.faiss_store import FaissStore

class Retriever:

    def __init__(
        self,
        config: dict
    ):

        self.config = config
        
        self.store = FaissStore()

        self.store.load(
            config["paths"]["index"]
        )

        self.embedder = Embedder(
            config["models"]["embedding"]
        )

        with open(
            config["paths"]["metadata"],
            "r",
            encoding="utf-8"
        ) as f:

            self.metadata = json.load(f)


    def search(
        self,
        query,
        k=None
    ):

        query_vector = self.embedder.encode(
            [query]
        )


        scores, indices = self.store.search(
            query_vector,
            k if k is not None else self.config["retrieval"]["top_k"]
        )


        results = []

        for score, idx in zip(
            scores[0],
            indices[0]
        ):

            results.append(
                {
                    "score": float(score),
                    "metadata": self.metadata[idx]
                }
            )

        return results