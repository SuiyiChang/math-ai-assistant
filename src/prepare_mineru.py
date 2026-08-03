import argparse
import json
from dataclasses import asdict
from pathlib import Path

from ingestion.mineru_v2_loader import MinerUV2Loader


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert MinerU content_list_v2.json to normalized JSONL blocks."
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Path to MinerU content_list_v2.json.",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Path of the generated blocks.jsonl.",
    )
    parser.add_argument(
        "--book-id",
        required=True,
        help="Stable identifier for the source book.",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    loader = MinerUV2Loader(
        json_path=args.input,
        book=args.book_id,
    )
    blocks = loader.load()

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        for block in blocks:
            json.dump(asdict(block), file, ensure_ascii=False)
            file.write("\n")

    represented_pages = sorted({block.pdf_page for block in blocks})

    first_page = represented_pages[0] if represented_pages else None
    last_page = represented_pages[-1] if represented_pages else None

    print(f"Book ID: {args.book_id}")
    print(f"Pages with retained blocks: {len(represented_pages)}")
    print(f"Retained PDF page range: {first_page}-{last_page}")
    print(f"Blocks written: {len(blocks)}")
    print(f"Output: {output_path}")


if __name__ == "__main__":
    main()
