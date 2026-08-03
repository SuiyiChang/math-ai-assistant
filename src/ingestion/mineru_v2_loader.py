import json
from pathlib import Path
from typing import Any

from schemas.block import DocumentBlock


class MinerUV2Loader:
    """Load MinerU content_list_v2.json into normalized document blocks."""

    ignored_block_types = {
        "page_header",
        "page_footer",
        "page_number",
    }

    def __init__(self, json_path: str | Path, book: str):
        self.json_path = Path(json_path)
        self.book = book

    def load(self) -> list[DocumentBlock]:
        if not self.json_path.is_file():
            raise FileNotFoundError(f"MinerU JSON file not found: {self.json_path}")

        with self.json_path.open("r", encoding="utf-8") as file:
            pages = json.load(file)

        if not isinstance(pages, list):
            raise ValueError("MinerU V2 root value must be a list of pages.")

        result: list[DocumentBlock] = []

        for pdf_page, page_blocks in enumerate(pages, start=1):
            if not isinstance(page_blocks, list):
                raise ValueError(f"Expected page {pdf_page} to contain a list of blocks.")

            printed_page = self._extract_printed_page(page_blocks)

            for block_index, raw_block in enumerate(page_blocks):
                if not isinstance(raw_block, dict):
                    continue

                block_type = str(raw_block.get("type", "unknown"))

                if block_type in self.ignored_block_types:
                    continue

                text = self._block_to_text(raw_block)
                image_paths = self._extract_image_paths(raw_block)

                # Skip blocks that contain neither usable text nor an image.
                if not text and not image_paths:
                    continue

                title_level = None
                content = raw_block.get("content")

                if block_type == "title" and isinstance(content, dict):
                    level = content.get("level")
                    if isinstance(level, int):
                        title_level = level

                bbox = raw_block.get("bbox")
                if not isinstance(bbox, list):
                    bbox = None

                result.append(
                    DocumentBlock(
                        book=self.book,
                        pdf_page=pdf_page,
                        printed_page=printed_page,
                        block_index=block_index,
                        block_type=block_type,
                        text=text,
                        bbox=bbox,
                        title_level=title_level,
                        image_paths=image_paths,
                    )
                )

        return result

    def _extract_printed_page(self, page_blocks: list[dict[str, Any]]) -> str | None:
        for block in page_blocks:
            if block.get("type") != "page_number":
                continue

            text = self._block_to_text(block)
            if text:
                return text

        return None

    def _block_to_text(self, block: dict[str, Any]) -> str:
        block_type = block.get("type")
        content = block.get("content")

        if not isinstance(content, dict):
            return ""

        if block_type == "equation_interline":
            math_content = content.get("math_content")

            if isinstance(math_content, str) and math_content.strip():
                return f"$$\n{math_content.strip()}\n$$"

            return ""

        if block_type == "list":
            return self._list_to_text(content)

        if block_type == "table":
            return self._table_to_text(content)

        content_keys = (
            "title_content",
            "paragraph_content",
            "page_footnote_content",
            "page_header_content",
            "page_footer_content",
            "page_number_content",
            "image_caption",
            "image_footnote",
            "chart_caption",
            "chart_footnote",
        )

        parts: list[str] = []

        for key in content_keys:
            value = content.get(key)

            if isinstance(value, list):
                extracted = self._segments_to_text(value)
                if extracted:
                    parts.append(extracted)

        return "\n".join(parts).strip()

    def _segments_to_text(self, segments: list[Any]) -> str:
        parts: list[str] = []

        for segment in segments:
            if not isinstance(segment, dict):
                continue

            segment_type = segment.get("type")
            value = segment.get("content")

            if not isinstance(value, str):
                continue

            if segment_type in {"equation_inline", "inline_formula"}:
                parts.append(f"${value.strip()}$")
            else:
                parts.append(value)

        return "".join(parts).strip()

    def _list_to_text(self, content: dict[str, Any]) -> str:
        list_items = content.get("list_items")

        if not isinstance(list_items, list):
            return ""

        items: list[str] = []

        for item in list_items:
            if not isinstance(item, dict):
                continue

            item_content = item.get("item_content")

            if not isinstance(item_content, list):
                continue

            text = self._segments_to_text(item_content)

            if text:
                items.append(f"- {text}")

        return "\n".join(items)

    def _table_to_text(self, content: dict[str, Any]) -> str:
        parts: list[str] = []

        caption = content.get("table_caption")
        if isinstance(caption, list):
            caption_text = self._segments_to_text(caption)
            if caption_text:
                parts.append(caption_text)

        html = content.get("html")
        if isinstance(html, str) and html.strip():
            parts.append(html.strip())

        footnote = content.get("table_footnote")
        if isinstance(footnote, list):
            footnote_text = self._segments_to_text(footnote)
            if footnote_text:
                parts.append(footnote_text)

        return "\n".join(parts)

    def _extract_image_paths(self, value: Any) -> list[str]:
        paths: list[str] = []

        def visit(item: Any) -> None:
            if isinstance(item, dict):
                for key, child in item.items():
                    if (
                        key in {"path", "image_path"}
                        and isinstance(child, str)
                        and child not in paths
                    ):
                        paths.append(child)

                    visit(child)

            elif isinstance(item, list):
                for child in item:
                    visit(child)

        visit(value)
        return paths
