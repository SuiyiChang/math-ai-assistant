from schemas.block import DocumentBlock
from structure.hierarchy_builder import HierarchyBuilder


def make_block(
    page: int,
    index: int,
    block_type: str,
    text: str,
    printed_page: str | None = None,
) -> DocumentBlock:
    return DocumentBlock(
        book="sample_book",
        pdf_page=page,
        block_index=index,
        block_type=block_type,
        text=text,
        printed_page=printed_page,
    )


def find_block_by_text(result, text: str):
    matches = [block for block in result if block.text == text]

    assert len(matches) == 1, (
        f"Expected exactly one block with text {text!r}, but found {len(matches)}."
    )

    return matches[0]


def test_builder_recovers_document_hierarchy() -> None:
    blocks = [
        # Front matter
        make_block(1, 0, "title", "Analysis I"),
        # Table of contents
        make_block(2, 0, "title", "Contents"),
        make_block(
            2,
            1,
            "title",
            "Chapter I Foundations",
        ),
        make_block(
            2,
            2,
            "paragraph",
            "1 Fundamentals of Logic 3",
        ),
        make_block(
            2,
            3,
            "paragraph",
            "2 Sets 8",
        ),
        # Body
        make_block(10, 0, "title", "Chapter I"),
        make_block(10, 1, "title", "Foundations"),
        make_block(
            11,
            0,
            "title",
            "1 Fundamentals of Logic",
            printed_page="3",
        ),
        make_block(
            11,
            1,
            "title",
            "Symbolic Logic",
            printed_page="3",
        ),
        make_block(
            11,
            2,
            "paragraph",
            "A statement is either true or false.",
            printed_page="3",
        ),
        make_block(
            12,
            0,
            "title",
            "12 Prove the following:",
            printed_page="4",
        ),
        make_block(
            20,
            0,
            "title",
            "2 Sets",
            printed_page="8",
        ),
        make_block(
            20,
            1,
            "title",
            "The Power Set",
            printed_page="8",
        ),
        make_block(
            21,
            0,
            "paragraph",
            "The power set contains all subsets.",
            printed_page="9",
        ),
        # Back matter
        make_block(30, 0, "title", "Bibliography"),
    ]

    result = HierarchyBuilder().build(blocks)

    assert len(result) == len(blocks)

    analysis_title = find_block_by_text(result, "Analysis I")
    assert analysis_title.region == "front_matter"
    assert analysis_title.heading_kind == "front_matter_title"
    assert analysis_title.is_indexable is False

    contents = find_block_by_text(result, "Contents")
    assert contents.region == "table_of_contents"
    assert contents.heading_kind == "toc_title"
    assert contents.is_indexable is False

    toc_section = find_block_by_text(
        result,
        "1 Fundamentals of Logic 3",
    )
    assert toc_section.region == "table_of_contents"
    assert toc_section.is_indexable is False

    chapter_label = find_block_by_text(result, "Chapter I")
    assert chapter_label.region == "body"
    assert chapter_label.chapter == "Chapter I Foundations"
    assert chapter_label.section is None
    assert chapter_label.subsection is None
    assert chapter_label.heading_kind == "chapter_label"

    chapter_title = find_block_by_text(result, "Foundations")
    assert chapter_title.chapter == "Chapter I Foundations"
    assert chapter_title.heading_kind == "chapter_title"

    first_section = find_block_by_text(
        result,
        "1 Fundamentals of Logic",
    )
    assert first_section.chapter == "Chapter I Foundations"
    assert first_section.section == "1 Fundamentals of Logic"
    assert first_section.subsection is None
    assert first_section.heading_kind == "section"

    subsection = find_block_by_text(result, "Symbolic Logic")
    assert subsection.chapter == "Chapter I Foundations"
    assert subsection.section == "1 Fundamentals of Logic"
    assert subsection.subsection == "Symbolic Logic"
    assert subsection.heading_kind == "subsection"

    paragraph = find_block_by_text(
        result,
        "A statement is either true or false.",
    )
    assert paragraph.chapter == "Chapter I Foundations"
    assert paragraph.section == "1 Fundamentals of Logic"
    assert paragraph.subsection == "Symbolic Logic"
    assert paragraph.heading_kind is None

    exercise = find_block_by_text(
        result,
        "12 Prove the following:",
    )
    assert exercise.section == "1 Fundamentals of Logic"
    assert exercise.subsection == "Symbolic Logic"
    assert exercise.heading_kind == "exercise_item"

    second_section = find_block_by_text(result, "2 Sets")
    assert second_section.chapter == "Chapter I Foundations"
    assert second_section.section == "2 Sets"
    assert second_section.subsection is None
    assert second_section.heading_kind == "section"

    power_set = find_block_by_text(result, "The Power Set")
    assert power_set.section == "2 Sets"
    assert power_set.subsection == "The Power Set"
    assert power_set.heading_kind == "subsection"

    bibliography = find_block_by_text(result, "Bibliography")
    assert bibliography.region == "back_matter"
    assert bibliography.heading_kind == "back_matter_title"
    assert bibliography.is_indexable is False


def test_builder_does_not_treat_exercise_as_section() -> None:
    blocks = [
        # The table of contents says that the real Section 6 is
        # "6 Completeness" on printed page 175.
        make_block(1, 0, "title", "Contents"),
        make_block(
            1,
            1,
            "paragraph",
            "6 Completeness 175",
        ),
        # Body
        make_block(10, 0, "title", "Chapter II"),
        make_block(10, 1, "title", "Convergence"),
        # This is an exercise heading, not Section 6.
        make_block(
            11,
            0,
            "title",
            "6 For the sequences",
            printed_page="174",
        ),
        # This is the real Section 6.
        make_block(
            12,
            0,
            "title",
            "6 Completeness",
            printed_page="175",
        ),
        make_block(
            12,
            1,
            "paragraph",
            "A Cauchy sequence is defined as follows.",
            printed_page="175",
        ),
    ]

    result = HierarchyBuilder().build(blocks)

    false_section = find_block_by_text(
        result,
        "6 For the sequences",
    )
    assert false_section.heading_kind != "section"
    assert false_section.section is None

    actual_section = find_block_by_text(
        result,
        "6 Completeness",
    )
    assert actual_section.heading_kind == "section"
    assert actual_section.chapter == "Chapter II Convergence"
    assert actual_section.section == "6 Completeness"
    assert actual_section.subsection is None

    paragraph = find_block_by_text(
        result,
        "A Cauchy sequence is defined as follows.",
    )
    assert paragraph.chapter == "Chapter II Convergence"
    assert paragraph.section == "6 Completeness"


def test_builder_rejects_section_with_wrong_printed_page() -> None:
    blocks = [
        make_block(1, 0, "title", "Contents"),
        make_block(
            1,
            1,
            "paragraph",
            "3 Compactness 250",
        ),
        make_block(10, 0, "title", "Chapter III"),
        make_block(
            10,
            1,
            "title",
            "Continuous Functions",
        ),
        make_block(
            11,
            0,
            "title",
            "3 Compactness",
            printed_page="249",
        ),
        make_block(
            12,
            0,
            "title",
            "3 Compactness",
            printed_page="250",
        ),
    ]

    result = HierarchyBuilder().build(blocks)

    compactness_blocks = [block for block in result if block.text == "3 Compactness"]

    assert len(compactness_blocks) == 2

    wrong_page_heading = compactness_blocks[0]
    correct_page_heading = compactness_blocks[1]

    assert wrong_page_heading.heading_kind != "section"
    assert wrong_page_heading.section is None

    assert correct_page_heading.heading_kind == "section"
    assert correct_page_heading.section == "3 Compactness"


def test_builder_requires_body_chapter() -> None:
    blocks = [
        make_block(1, 0, "title", "Analysis I"),
        make_block(2, 0, "title", "Contents"),
        make_block(
            2,
            1,
            "paragraph",
            "1 Fundamentals of Logic 3",
        ),
    ]

    builder = HierarchyBuilder()

    try:
        builder.build(blocks)
    except ValueError as error:
        assert "first body chapter" in str(error)
    else:
        raise AssertionError("Expected ValueError.")
