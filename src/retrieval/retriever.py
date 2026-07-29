import json
import numpy as np

from embedding.embedder import Embedder
from vectorstore.faiss_store import FaissStore

class Retriever:

    def __init__(
        self,
        store_path,
        metadata_path,
        model_path
    ):

        self.store = FaissStore()

        self.store.load(
            store_path
        )

        self.embedder = Embedder(
            model_path
        )

        with open(
            metadata_path,
            "r",
            encoding="utf-8"
        ) as f:

            self.metadata = json.load(f)


    def search(
        self,
        query,
        k=3
    ):

        query_vector = self.embedder.encode(
            [query]
        )


        scores, indices = self.store.search(
            query_vector,
            k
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