from pipeline.ingest import ingest
from pipeline.build_index import build_embeddings


def main():

    chunks = ingest(
        "data/raw/test.pdf"
    )

    print(
        f"Chunks: {len(chunks)}"
    )


    vectors = build_embeddings(
        chunks,
        "models/bge-small-en-v1.5"
    )


    print(
        vectors.shape
    )


if __name__ == "__main__":
    main()