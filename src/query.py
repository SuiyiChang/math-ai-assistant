from retrieval.retriever import Retriever
from utils.config import load_config


def main():

    config = load_config()

    retriever = Retriever(config)

    query = "How does Amann define the quantifier ∀?"

    results = retriever.search(query)

    for r in results:
        print(r["score"])
        print(r["metadata"]["text"][:500])


if __name__ == "__main__":
    main()
