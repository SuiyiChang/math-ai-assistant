from retrieval.retriever import Retriever


def main():

    retriever = Retriever(
        store_path=(
            "data/processed/vectorstore/index.faiss"
        ),
        metadata_path=(
            "data/processed/vectorstore/metadata.json"
        ),
        model_path=(
            "models/bge-small-en-v1.5"
        )
    )


    query = (
        "How does Amann define the quantifier ∀?"
    )


    results = retriever.search(
        query,
        k=3
    )


    for result in results:

        print(
            "\nScore:",
            result["score"]
        )

        print(
            result["metadata"]["text"][:500]
        )


if __name__ == "__main__":
    main()