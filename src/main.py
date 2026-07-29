from pipeline.ingest import ingest
from pipeline.build_index import build_index

from retrieval.retriever import Retriever


def main():

    chunks = ingest(
        "data/raw/test.pdf"
    )


    store = build_index(
        chunks,
        "models/bge-small-en-v1.5"
    )


    retriever = Retriever(
        store,
        "data/processed/metadata.json",
        "models/bge-small-en-v1.5"
    )


    results = retriever.search(
        "How does Amann define the quantifier ∀?",
        k=3
    )


    for r in results:

        print(
            "\nScore:",
            r["score"]
        )

        print(
            r["metadata"]["text"][:500]
        )


if __name__ == "__main__":
    main()