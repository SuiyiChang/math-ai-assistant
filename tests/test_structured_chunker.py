import pytest

from chunker.structured_chunker import StructuredChunker
from schemas.structured_block import StructuredBlock


def make_block(
    *,
    page: int,
    index: int,
    text: str,
    chapter: str = "Chapter I",
    section: str = "1 Introduction",
    subsection: str | None = None,
    printed_page: str | None = None,
    is_indexable: bool = True,
) -> StructuredBlock:
    return StructuredBlock(
        book="sample_book",
        pdf_page=page,
        block_index=index,
        block_type="paragraph",
        text=text,
        printed_page=printed_page,
        region="body",
        chapter=chapter,
        section=section,
        subsection=subsection,
        is_indexable=is_indexable,
    )


def test_chunker_groups_blocks_with_same_structure() -> None:
    blocks = [
        make_block(
            page=10,
            index=0,
            text="First paragraph.",
            printed_page="1",
        ),
        make_block(
            page=10,
            index=1,
            text="Second paragraph.",
            printed_page="1",
        ),
        make_block(
            page=11,
            index=0,
            text="Third paragraph.",
            printed_page="2",
        ),
    ]

    chunks = StructuredChunker(max_chars=200).chunk(blocks)

    assert len(chunks) == 1

    chunk = chunks[0]

    assert chunk.chunk_id == "sample_book:00000"
    assert chunk.text == ("First paragraph.\n\nSecond paragraph.\n\nThird paragraph.")

    assert chunk.chapter == "Chapter I"
    assert chunk.section == "1 Introduction"
    assert chunk.subsection is None

    assert chunk.pdf_page_start == 10
    assert chunk.pdf_page_end == 11
    assert chunk.printed_page_start == "1"
    assert chunk.printed_page_end == "2"

    assert chunk.source_blocks == [
        "10:0",
        "10:1",
        "11:0",
    ]


def test_chunker_splits_when_structure_changes() -> None:
    blocks = [
        make_block(
            page=10,
            index=0,
            text="Content in the first section.",
            section="1 Introduction",
        ),
        make_block(
            page=11,
            index=0,
            text="Content in the second section.",
            section="2 Sets",
        ),
    ]

    chunks = StructuredChunker(max_chars=500).chunk(blocks)

    assert len(chunks) == 2

    assert chunks[0].section == "1 Introduction"
    assert chunks[0].text == "Content in the first section."

    assert chunks[1].section == "2 Sets"
    assert chunks[1].text == "Content in the second section."


def test_chunker_splits_when_length_limit_is_exceeded() -> None:
    blocks = [
        make_block(
            page=10,
            index=0,
            text="A" * 40,
        ),
        make_block(
            page=10,
            index=1,
            text="B" * 40,
        ),
    ]

    chunks = StructuredChunker(max_chars=60).chunk(blocks)

    assert len(chunks) == 2
    assert chunks[0].text == "A" * 40
    assert chunks[1].text == "B" * 40


def test_chunker_ignores_non_indexable_and_empty_blocks() -> None:
    blocks = [
        make_block(
            page=1,
            index=0,
            text="Table of contents",
            is_indexable=False,
        ),
        make_block(
            page=10,
            index=0,
            text="   ",
        ),
        make_block(
            page=11,
            index=0,
            text="Useful body text.",
        ),
    ]

    chunks = StructuredChunker(max_chars=500).chunk(blocks)

    assert len(chunks) == 1
    assert chunks[0].text == "Useful body text."
    assert chunks[0].source_blocks == ["11:0"]


def test_chunker_rejects_invalid_max_chars() -> None:
    with pytest.raises(
        ValueError,
        match="max_chars must be greater than zero",
    ):
        StructuredChunker(max_chars=0)
