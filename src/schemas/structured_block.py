from dataclasses import dataclass, field

from schemas.block import DocumentBlock


@dataclass(slots=True)
class StructuredBlock:
    """A document block enriched with book hierarchy metadata."""

    book: str
    pdf_page: int
    block_index: int
    block_type: str
    text: str

    bbox: list[float] | None = None
    printed_page: str | None = None
    title_level: int | None = None
    image_paths: list[str] = field(default_factory=list)

    region: str = "body"
    chapter: str | None = None
    section: str | None = None
    subsection: str | None = None
    heading_kind: str | None = None
    is_indexable: bool = True

    @classmethod
    def from_document_block(
        cls,
        block: DocumentBlock,
        *,
        region: str,
        chapter: str | None = None,
        section: str | None = None,
        subsection: str | None = None,
        heading_kind: str | None = None,
        is_indexable: bool = True,
    ) -> "StructuredBlock":
        return cls(
            book=block.book,
            pdf_page=block.pdf_page,
            block_index=block.block_index,
            block_type=block.block_type,
            text=block.text,
            bbox=block.bbox,
            printed_page=block.printed_page,
            title_level=block.title_level,
            image_paths=list(block.image_paths),
            region=region,
            chapter=chapter,
            section=section,
            subsection=subsection,
            heading_kind=heading_kind,
            is_indexable=is_indexable,
        )
