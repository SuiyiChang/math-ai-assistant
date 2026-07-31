from dataclasses import dataclass


@dataclass
class DocumentPage:
    book: str
    page: int
    text: str
