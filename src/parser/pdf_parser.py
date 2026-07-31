from pathlib import Path

import fitz

from parser.base import BaseParser
from schemas.document import DocumentPage


class PDFParser(BaseParser):
    def __init__(self, pdf_path, book):
        self.pdf_path = Path(pdf_path)
        self.book = book

    def parse(self):
        doc = fitz.open(self.pdf_path)

        pages = []

        for page_number, page in enumerate(doc):
            text = page.get_text()

            if not text:
                continue

            pages.append(DocumentPage(self.book, page=page_number + 1, text=text))

        return pages
