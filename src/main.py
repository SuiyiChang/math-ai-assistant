from pipeline.ingest import ingest


def main():

    chunks = ingest(
        "data/raw/test.pdf"
    )

    print(len(chunks))
    print(chunks[0])


if __name__ == "__main__":
    main()