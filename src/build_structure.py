import argparse
import json
from collections import Counter
from dataclasses import asdict
from pathlib import Path

from schemas.block import DocumentBlock
from structure.hierarchy_builder import HierarchyBuilder


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=("Add chapter and section hierarchy to normalized document blocks.")
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Path to blocks.jsonl.",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Path to structured_blocks.jsonl.",
    )

    return parser.parse_args()


def load_blocks(path: str | Path) -> list[DocumentBlock]:
    input_path = Path(path)

    if not input_path.is_file():
        raise FileNotFoundError(f"Blocks JSONL file not found: {input_path}")

    blocks: list[DocumentBlock] = []

    with input_path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                value = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"Invalid JSON on line {line_number}.") from error

            blocks.append(DocumentBlock(**value))

    return blocks


def main() -> None:
    args = parse_args()

    blocks = load_blocks(args.input)

    builder = HierarchyBuilder()
    structured_blocks = builder.build(blocks)

    output_path = Path(args.output)
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with output_path.open("w", encoding="utf-8") as file:
        for block in structured_blocks:
            json.dump(
                asdict(block),
                file,
                ensure_ascii=False,
            )
            file.write("\n")

    region_counts = Counter(block.region for block in structured_blocks)
    heading_counts = Counter(
        block.heading_kind for block in structured_blocks if block.heading_kind is not None
    )

    chapters = {block.chapter for block in structured_blocks if block.chapter is not None}
    sections = {
        (block.chapter, block.section) for block in structured_blocks if block.section is not None
    }

    indexable_count = sum(block.is_indexable for block in structured_blocks)

    print(f"Input blocks: {len(blocks)}")
    print(f"Output blocks: {len(structured_blocks)}")
    print(f"Indexable blocks: {indexable_count}")
    print(f"Chapters detected: {len(chapters)}")
    print(f"Sections detected: {len(sections)}")
    print(f"Regions: {dict(region_counts)}")
    print(f"Heading kinds: {dict(heading_counts)}")
    print(f"Output: {output_path}")


if __name__ == "__main__":
    main()
