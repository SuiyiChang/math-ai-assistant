import argparse
import json
from pathlib import Path

from embedding.embedder import Embedder
from vectorstore.faiss_store import FaissStore


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Search a FAISS retrieval index.")

    parser.add_argument(
        "--query",
        required=True,
        help="Question or search query.",
    )
    parser.add_argument(
        "--index",
        required=True,
        help="Path to index.faiss.",
    )
    parser.add_argument(
        "--metadata",
        required=True,
        help="Path to metadata.json.",
    )
    parser.add_argument(
        "--model",
        required=True,
        help="Embedding model used to build the index.",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=5,
        help="Number of results to return.",
    )

    return parser.parse_args()


def load_metadata(path: str | Path) -> list[dict]:
    metadata_path = Path(path)

    if not metadata_path.is_file():
        raise FileNotFoundError(f"Metadata file not found: {metadata_path}")

    with metadata_path.open("r", encoding="utf-8") as file:
        metadata = json.load(file)

    if not isinstance(metadata, list):
        raise ValueError("Metadata root value must be a list.")

    return metadata


def format_location(item: dict) -> str:
    hierarchy = [
        item.get("chapter"),
        item.get("section"),
        item.get("subsection"),
    ]

    return " > ".join(value for value in hierarchy if value)


def main() -> None:
    args = parse_args()

    if args.top_k <= 0:
        raise ValueError("top-k must be greater than zero.")

    metadata = load_metadata(args.metadata)

    store = FaissStore()
    store.load(args.index)

    if store.index.ntotal != len(metadata):
        raise ValueError(
            "FAISS index size does not match metadata size: "
            f"{store.index.ntotal} != {len(metadata)}"
        )

    embedder = Embedder(args.model)
    query_vector = embedder.encode([args.query])

    result_count = min(args.top_k, len(metadata))

    scores, indices = store.search(
        query_vector,
        k=result_count,
    )

    print(f"\nQuery: {args.query}")
    print(f"Results: {result_count}")

    for rank, (score, index) in enumerate(
        zip(scores[0], indices[0]),
        start=1,
    ):
        if index < 0:
            continue

        item = metadata[int(index)]
        location = format_location(item)

        print("\n" + "=" * 80)
        print(f"Rank: {rank}")
        print(f"Score: {float(score):.4f}")
        print(f"Chunk ID: {item.get('chunk_id')}")

        if location:
            print(f"Location: {location}")

        print(f"PDF pages: {item.get('pdf_page_start')}-{item.get('pdf_page_end')}")
        print(f"Printed pages: {item.get('printed_page_start')}-{item.get('printed_page_end')}")
        print("-" * 80)
        print(item.get("text", ""))


if __name__ == "__main__":
    main()
