import fitz
from pathlib import Path


class PDFParser:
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
                {
                    "page": page_number + 1,
                    "text": text
                }
            )

        return pages