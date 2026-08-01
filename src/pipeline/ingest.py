from chunker.text_chunker import TextChunker


def ingest(parser, config):

    pages = parser.parse()

    chunker = TextChunker(config["chunk"]["max_chars"])

    chunks = chunker.chunk(pages)

    print(f"Chunks: {len(chunks)}")

    return chunks
