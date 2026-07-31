from parser.pdf_parser import PDFParser
from pipeline.build_index import build_index
from pipeline.ingest import ingest
from utils.config import load_config


def main():

    config = load_config()

    parser = PDFParser(config["paths"]["pdf"], config["document"]["book"])

    chunks = ingest(parser, config)

    print(f"Chunks: {len(chunks)}")

    build_index(chunks, config)

    print("Index built successfully.")


if __name__ == "__main__":
    main()
