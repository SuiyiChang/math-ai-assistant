from dataclasses import dataclass


@dataclass
class TextChunk:
    book: str
    page_start: int
    page_end: int
    text: str
