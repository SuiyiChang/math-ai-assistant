from dataclasses import dataclass, field


@dataclass(slots=True)
class RetrievalChunk:
    """A text chunk prepared for retrieval and embedding."""

    chunk_id: str
    book: str
    text: str

    chapter: str | None
    section: str | None
    subsection: str | None

    pdf_page_start: int
    pdf_page_end: int

    printed_page_start: str | None
    printed_page_end: str | None

    source_blocks: list[str] = field(default_factory=list)
