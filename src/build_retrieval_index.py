import argparse
import json
from pathlib import Path

from embedding.embedder import Embedder
from schemas.retrieval_chunk import RetrievalChunk
from vectorstore.faiss_store import FaissStore
from vectorstore.metadata import save_metadata


def load_chunks(path: str | Path) -> list[RetrievalChunk]:
    input_path = Path(path)

    if not input_path.is_file():
        raise FileNotFoundError(f"Retrieval chunks file not found: {input_path}")

    chunks: list[RetrievalChunk] = []

    with input_path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                value = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"Invalid JSON on line {line_number}.") from error

            chunks.append(RetrievalChunk(**value))

    if not chunks:
        raise ValueError("No retrieval chunks were loaded.")

    return chunks


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a FAISS index from retrieval chunks.")

    parser.add_argument(
        "--input",
        required=True,
        help="Path to retrieval_chunks.jsonl.",
    )
    parser.add_argument(
        "--index",
        required=True,
        help="Output path for index.faiss.",
    )
    parser.add_argument(
        "--metadata",
        required=True,
        help="Output path for metadata.json.",
    )
    parser.add_argument(
        "--model",
        required=True,
        help="Sentence-transformers model path or name.",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    chunks = load_chunks(args.input)
    texts = [chunk.text for chunk in chunks]

    print(f"Retrieval chunks loaded: {len(chunks)}")
    print(f"Loading embedding model: {args.model}")

    embedder = Embedder(args.model)
    vectors = embedder.encode(texts)

    print(f"Embedding shape: {vectors.shape}")

    store = FaissStore(vectors.shape[1])
    store.add(vectors)
    store.save(args.index)

    save_metadata(chunks, args.metadata)

    print(f"FAISS index size: {store.index.ntotal}")
    print(f"Index saved to: {args.index}")
    print(f"Metadata saved to: {args.metadata}")


if __name__ == "__main__":
    main()
