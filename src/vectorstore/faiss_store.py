import faiss
import numpy as np


class FaissStore:

    def __init__(self, dimension):

        self.index = faiss.IndexFlatIP(
            dimension
        )


    def add(self, vectors):

        vectors = np.asarray(
            vectors
        ).astype("float32")

        self.index.add(
            vectors
        )


    def search(
        self,
        query_vector,
        k=3
    ):

        query_vector = np.asarray(
            query_vector
        ).astype("float32")

        scores, indices = self.index.search(
            query_vector,
            k
        )

        return scores, indices