from parser.markdown_parser import MarkdownParser
from parser.pdf_parser import PDFParser


def create_parser(config):

    parser_type = config["parser"]["type"]

    book = config["document"]["book"]

    if parser_type == "pdf":
        return PDFParser(config["paths"]["pdf"], book)

    elif parser_type == "markdown":
        return MarkdownParser(config["paths"]["markdown"], book)

    else:
        raise ValueError(f"Unknown parser type: {parser_type}")
