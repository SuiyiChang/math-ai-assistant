import faiss
import numpy as np


class FaissStore:

    def __init__(self, dimension=None):

        if dimension is not None:
            self.index = faiss.IndexFlatIP(
                dimension
            )
        else:
            self.index = None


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

    def save(self, path):

        faiss.write_index(
            self.index,
            path
        )


    def load(self, path):

        self.index = faiss.read_index(
            path
        )