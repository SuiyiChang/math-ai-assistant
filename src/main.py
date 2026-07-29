from pipeline.ingest import ingest
from pipeline.build_index import build_index


def main():

    chunks = ingest(
        "data/raw/test.pdf"
    )


    store = build_index(
        chunks,
        "models/bge-small-en-v1.5"
    )


    print(
        store.index.ntotal
    )


if __name__ == "__main__":
    main()