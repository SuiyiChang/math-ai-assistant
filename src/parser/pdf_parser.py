import fitz
from pathlib import Path
from schemas.document import DocumentPage
from parser.base import BaseParser

class PDFParser(BaseParser):
    def __init__(self, pdf_path):
        self.pdf_path = Path(pdf_path)

    def parse(self):
        doc = fitz.open(self.pdf_path)

        pages = []

        for page_number, page in enumerate(doc):
            text = page.get_text()

            if not text:
                continue
            
            pages.append(
                DocumentPage(
                    book="Amann Analysis I",
                    page=page_number+1,
                    text=text
                    )
                )

        return pages
