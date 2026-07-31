from pipeline.ingest import ingest
from pipeline.build_index import build_index
from utils.config import load_config
from parser.pdf_parser import PDFParser

def main():
     
    config = load_config()

    parser = PDFParser(config["paths"]["pdf"])

    chunks = ingest(
        parser
    )

    print(
        f"Chunks: {len(chunks)}"
    )

    build_index(
        chunks,
        config
    )

    print(
        "Index built successfully."
    )


if __name__ == "__main__":
    main()