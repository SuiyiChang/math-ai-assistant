from retrieval.retriever import Retriever
from utils.config import load_config


def main():

    config = load_config()


    retriever = Retriever(
        config
    )


    results = retriever.search(
        "How does Amann define the quantifier ∀?",
    )


    for r in results:

        print(r["score"])
        print(
            r["metadata"]["text"][:500]
        )


if __name__ == "__main__":
    main()