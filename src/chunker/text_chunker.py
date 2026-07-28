from schemas.document import DocumentPage
from schemas.chunk import TextChunk


class TextChunker:

    def __init__(
        self,
        max_chars=1000
    ):
        self.max_chars = max_chars


    def chunk(
        self,
        pages: list[DocumentPage]
    ):

        chunks = []

        for page in pages:

            paragraphs = (
                page.text
                .split("\n\n")
            )

            current = ""

            for para in paragraphs:

                if len(current)+len(para) <= self.max_chars:

                    current += para + "\n"

                else:

                    chunks.append(
                        TextChunk(
                            book=page.book,
                            page_start=page.page,
                            page_end=page.page,
                            text=current
                        )
                    )

                    current = para + "\n"


            if current:

                chunks.append(
                    TextChunk(
                        book=page.book,
                        page_start=page.page,
                        page_end=page.page,
                        text=current
                    )
                )

        return chunks