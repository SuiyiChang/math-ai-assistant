import argparse
import json
from dataclasses import asdict
from pathlib import Path

from chunker.structured_chunker import StructuredChunker
from schemas.structured_block import StructuredBlock


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=("Convert structured document blocks into retrieval chunks.")
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Path to structured_blocks.jsonl.",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Path to retrieval_chunks.jsonl.",
    )
    parser.add_argument(
        "--max-chars",
        type=int,
        default=1200,
        help="Soft maximum number of characters per chunk.",
    )

    return parser.parse_args()


def load_structured_blocks(
    path: str | Path,
) -> list[StructuredBlock]:
    input_path = Path(path)

    if not input_path.is_file():
        raise FileNotFoundError(f"Structured blocks file not found: {input_path}")

    blocks: list[StructuredBlock] = []

    with input_path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                value = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"Invalid JSON on line {line_number}.") from error

            blocks.append(StructuredBlock(**value))

    return blocks


def main() -> None:
    args = parse_args()

    blocks = load_structured_blocks(args.input)

    chunker = StructuredChunker(
        max_chars=args.max_chars,
    )
    chunks = chunker.chunk(blocks)

    output_path = Path(args.output)
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with output_path.open("w", encoding="utf-8") as file:
        for chunk in chunks:
            json.dump(
                asdict(chunk),
                file,
                ensure_ascii=False,
            )
            file.write("\n")

    lengths = [len(chunk.text) for chunk in chunks]

    over_limit_count = sum(length > args.max_chars for length in lengths)

    average_length = sum(lengths) / len(lengths) if lengths else 0

    print(f"Input blocks: {len(blocks)}")
    print(f"Retrieval chunks: {len(chunks)}")
    print(f"Max characters: {args.max_chars}")
    print(f"Average chunk length: {average_length:.1f}")
    print(f"Shortest chunk: {min(lengths, default=0)}")
    print(f"Longest chunk: {max(lengths, default=0)}")
    print(f"Chunks over soft limit: {over_limit_count}")
    print(f"Output: {output_path}")


if __name__ == "__main__":
    main()
