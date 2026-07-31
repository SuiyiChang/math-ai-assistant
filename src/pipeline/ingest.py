from chunker.text_chunker import TextChunker


def ingest(parser, config):

    pages = parser.parse()

    print("Pages:", len(pages))

    for p in pages[:3]:
        print(p.page, len(p.text))

    chunker = TextChunker(config["chunk"]["max_chars"])

    chunks = chunker.chunk(pages)

    print("Chunks:", len(chunks))

    return chunks
