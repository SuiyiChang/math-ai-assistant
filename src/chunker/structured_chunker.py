from schemas.retrieval_chunk import RetrievalChunk
from schemas.structured_block import StructuredBlock


class StructuredChunker:
    """Group consecutive structured blocks into retrieval chunks."""

    def __init__(self, max_chars: int = 1200):
        if max_chars <= 0:
            raise ValueError("max_chars must be greater than zero.")

        self.max_chars = max_chars

    def chunk(
        self,
        blocks: list[StructuredBlock],
    ) -> list[RetrievalChunk]:
        chunks: list[RetrievalChunk] = []

        current_blocks: list[StructuredBlock] = []
        current_key: (
            tuple[
                str,
                str | None,
                str | None,
                str | None,
            ]
            | None
        ) = None

        for block in blocks:
            if not block.is_indexable:
                continue

            if not block.text.strip():
                continue

            block_key = self._structure_key(block)

            structure_changed = current_blocks and block_key != current_key

            size_exceeded = (
                current_blocks
                and self._combined_length(
                    current_blocks,
                    block,
                )
                > self.max_chars
            )

            if structure_changed or size_exceeded:
                chunks.append(
                    self._build_chunk(
                        current_blocks,
                        chunk_number=len(chunks),
                    )
                )
                current_blocks = []

            if not current_blocks:
                current_key = block_key

            current_blocks.append(block)

        if current_blocks:
            chunks.append(
                self._build_chunk(
                    current_blocks,
                    chunk_number=len(chunks),
                )
            )

        return chunks

    def _structure_key(
        self,
        block: StructuredBlock,
    ) -> tuple[
        str,
        str | None,
        str | None,
        str | None,
    ]:
        return (
            block.book,
            block.chapter,
            block.section,
            block.subsection,
        )

    def _combined_length(
        self,
        current_blocks: list[StructuredBlock],
        next_block: StructuredBlock,
    ) -> int:
        current_text_length = sum(len(block.text) for block in current_blocks)

        separator_length = 2 * len(current_blocks)

        return current_text_length + separator_length + len(next_block.text)

    def _build_chunk(
        self,
        blocks: list[StructuredBlock],
        *,
        chunk_number: int,
    ) -> RetrievalChunk:
        first = blocks[0]
        last = blocks[-1]

        printed_pages = [block.printed_page for block in blocks if block.printed_page is not None]

        printed_page_start = printed_pages[0] if printed_pages else None
        printed_page_end = printed_pages[-1] if printed_pages else None

        text = "\n\n".join(block.text.strip() for block in blocks)

        source_blocks = [f"{block.pdf_page}:{block.block_index}" for block in blocks]

        return RetrievalChunk(
            chunk_id=(f"{first.book}:{chunk_number:05d}"),
            book=first.book,
            text=text,
            chapter=first.chapter,
            section=first.section,
            subsection=first.subsection,
            pdf_page_start=first.pdf_page,
            pdf_page_end=last.pdf_page,
            printed_page_start=printed_page_start,
            printed_page_end=printed_page_end,
            source_blocks=source_blocks,
        )
