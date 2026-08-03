from dataclasses import dataclass, field


@dataclass(slots=True)
class DocumentBlock:
    """A normalized document block imported from MinerU."""

    book: str
    pdf_page: int
    block_index: int
    block_type: str
    text: str

    bbox: list[float] | None = None
    printed_page: str | None = None
    title_level: int | None = None
    image_paths: list[str] = field(default_factory=list)
