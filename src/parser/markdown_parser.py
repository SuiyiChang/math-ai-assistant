from pathlib import Path

from parser.base import BaseParser
from schemas.document import DocumentPage


class MarkdownParser(BaseParser):
    def __init__(self, markdown_path: str, book: str):

        self.markdown_path = Path(markdown_path)

        self.book = book

    def parse(self) -> list[DocumentPage]:

        text = self.markdown_path.read_text(encoding="utf-8")

        return [DocumentPage(book=self.book, page=1, text=text)]
