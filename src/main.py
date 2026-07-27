from parser.pdf_parser import PDFParser


def main():
    parser = PDFParser(
        "data/raw/test.pdf"
    )

    pages = parser.parse()

    print(
        f"Loaded {len(pages)} pages"
    )

    print(
        pages[2]
    )


if __name__ == "__main__":
    main()