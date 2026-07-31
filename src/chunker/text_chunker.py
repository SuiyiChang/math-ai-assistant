from schemas.chunk import TextChunk
from schemas.document import DocumentPage


class TextChunker:
    def __init__(self, max_chars: int):
        self.max_chars = max_chars
        print(f"TextChunker initialized with max_chars={self.max_chars}")

    def split_text(self, text: str) -> list[str]:

        chunks = []

        start = 0

        while start < len(text):
            end = start + self.max_chars

            chunks.append(text[start:end])

            start = end

        return chunks

    def chunk(self, pages: list[DocumentPage]) -> list[TextChunk]:

        chunks = []

        for page in pages:
            paragraphs = page.text.split("\n\n")

            current = ""

            for para in paragraphs:
                # 情况1：
                # 当前段落太长，需要强制切分

                if len(para) > self.max_chars:
                    # 先保存之前积累的内容

                    if current:
                        chunks.append(
                            TextChunk(
                                book=page.book,
                                page_start=page.page,
                                page_end=page.page,
                                text=current,
                            )
                        )

                        current = ""

                    # 切割长段落

                    pieces = self.split_text(para)

                    for piece in pieces:
                        chunks.append(
                            TextChunk(
                                book=page.book,
                                page_start=page.page,
                                page_end=page.page,
                                text=piece,
                            )
                        )

                # 情况2：
                # 段落长度正常

                else:
                    if len(current) + len(para) <= self.max_chars:
                        current += para + "\n"

                    else:
                        if current:
                            chunks.append(
                                TextChunk(
                                    book=page.book,
                                    page_start=page.page,
                                    page_end=page.page,
                                    text=current,
                                )
                            )

                        current = para + "\n"

            # 处理页面最后剩余内容

            if current:
                chunks.append(
                    TextChunk(
                        book=page.book,
                        page_start=page.page,
                        page_end=page.page,
                        text=current,
                    )
                )

        return chunks
