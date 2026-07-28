import json
from dataclasses import asdict
from parser.pdf_parser import PDFParser
from chunker.text_chunker import TextChunker

def main():

    parser = PDFParser(
        "data/raw/test.pdf"
    )

    pages = parser.parse()

    print(f"Loaded {len(pages)} pages")


    with open(
        "data/processed/pages.json",
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            [asdict(page) for page in pages],
            f,
            ensure_ascii=False,
            indent=2
        )

    chunker = TextChunker()

    chunks = chunker.chunk(pages)

    print(len(chunks))

    print(chunks[0])


if __name__ == "__main__":
    main()