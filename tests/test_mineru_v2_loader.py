import json
from pathlib import Path
from typing import Any

import pytest

from ingestion.mineru_v2_loader import MinerUV2Loader


def write_json(tmp_path: Path, value: Any) -> Path:
    json_path = tmp_path / "sample_content_list_v2.json"
    json_path.write_text(
        json.dumps(value, ensure_ascii=False),
        encoding="utf-8",
    )
    return json_path


def test_load_normalizes_mineru_blocks(tmp_path: Path) -> None:
    pages = [
        [
            {
                "type": "page_header",
                "content": {"page_header_content": [{"type": "text", "content": "I Foundations"}]},
                "bbox": [10, 10, 100, 20],
            },
            {
                "type": "page_number",
                "content": {"page_number_content": [{"type": "text", "content": "3"}]},
                "bbox": [900, 10, 920, 20],
            },
            {
                "type": "title",
                "content": {
                    "title_content": [{"type": "text", "content": "1 Fundamentals of Logic"}],
                    "level": 1,
                },
                "bbox": [50, 70, 400, 100],
            },
            {
                "type": "paragraph",
                "content": {
                    "paragraph_content": [
                        {"type": "text", "content": "Let "},
                        {"type": "equation_inline", "content": "x \\in X"},
                        {"type": "text", "content": " be arbitrary."},
                    ]
                },
                "bbox": [50, 110, 900, 150],
            },
            {
                "type": "equation_interline",
                "content": {
                    "math_content": "x ^ 2 + y ^ 2 = z ^ 2",
                    "image_source": {
                        "path": "images/equation.jpg",
                    },
                },
                "bbox": [300, 170, 700, 220],
            },
        ],
        [
            {
                "type": "image",
                "content": {
                    "image_source": {
                        "path": "images/diagram.jpg",
                    },
                    "image_caption": [{"type": "text", "content": "A mathematical diagram"}],
                },
                "bbox": [100, 100, 800, 600],
            },
            {
                "type": "table",
                "content": {
                    "table_caption": [{"type": "text", "content": "Truth table"}],
                    "html": "<table><tr><td>T</td></tr></table>",
                    "table_footnote": [],
                    "image_source": {
                        "path": "images/table.jpg",
                    },
                },
                "bbox": [100, 650, 800, 850],
            },
        ],
    ]

    json_path = write_json(tmp_path, pages)

    loader = MinerUV2Loader(
        json_path=json_path,
        book="sample_book",
    )
    blocks = loader.load()

    assert len(blocks) == 5

    title = blocks[0]
    assert title.book == "sample_book"
    assert title.pdf_page == 1
    assert title.printed_page == "3"
    assert title.block_type == "title"
    assert title.title_level == 1
    assert title.text == "1 Fundamentals of Logic"

    paragraph = blocks[1]
    assert paragraph.text == "Let $x \\in X$ be arbitrary."
    assert paragraph.printed_page == "3"

    equation = blocks[2]
    assert equation.text == "$$\nx ^ 2 + y ^ 2 = z ^ 2\n$$"
    assert equation.image_paths == ["images/equation.jpg"]

    image = blocks[3]
    assert image.pdf_page == 2
    assert image.text == "A mathematical diagram"
    assert image.image_paths == ["images/diagram.jpg"]

    table = blocks[4]
    assert "Truth table" in table.text
    assert "<table>" in table.text
    assert table.image_paths == ["images/table.jpg"]

    assert all(block.block_type != "page_header" for block in blocks)
    assert all(block.block_type != "page_number" for block in blocks)


def test_load_rejects_non_list_root(tmp_path: Path) -> None:
    json_path = write_json(tmp_path, {"pages": []})

    loader = MinerUV2Loader(
        json_path=json_path,
        book="sample_book",
    )

    with pytest.raises(
        ValueError,
        match="root value must be a list",
    ):
        loader.load()


def test_load_rejects_missing_file(tmp_path: Path) -> None:
    loader = MinerUV2Loader(
        json_path=tmp_path / "missing.json",
        book="sample_book",
    )

    with pytest.raises(
        FileNotFoundError,
        match="MinerU JSON file not found",
    ):
        loader.load()
