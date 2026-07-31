from parser.pdf_parser import PDFParser
from chunker.text_chunker import TextChunker


def ingest(parser):
    
    pages = parser.parse()

    chunker = TextChunker()

    chunks = chunker.chunk(pages)

    return chunks