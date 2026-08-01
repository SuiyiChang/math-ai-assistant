from parser.factory import create_parser
from pipeline.build_index import build_index
from pipeline.ingest import ingest
from utils.config import load_config


def main():

    config = load_config()

    parser = create_parser(config)

    chunks = ingest(parser, config)

    build_index(chunks, config)

    print("Index built successfully.")


if __name__ == "__main__":
    main()
