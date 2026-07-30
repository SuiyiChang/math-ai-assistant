from parser.pdf_parser import PDFParser
from chunker.text_chunker import TextChunker


def ingest(config: dict):

    pdf_path = config["paths"]["pdf"]
    
    parser = PDFParser(pdf_path)

    pages = parser.parse()

    chunker = TextChunker()

    chunks = chunker.chunk(pages)

    return chunks