import re
from collections.abc import Callable

from schemas.block import DocumentBlock
from schemas.structured_block import StructuredBlock


class HierarchyBuilder:
    """Recover a first-pass hierarchy from normalized document blocks."""

    chapter_marker_pattern = re.compile(
        r"^(?:Chapter\s+[IVXLCDM]+|Appendix)$",
        re.IGNORECASE,
    )

    section_heading_pattern = re.compile(r"^(?P<number>\d{1,2})\s+\S.*$")

    running_header_pattern = re.compile(
        r"^[IVXLCDM]+\.\d+\s+.+$",
        re.IGNORECASE,
    )

    semantic_label_pattern = re.compile(
        r"^\d+\.\d+\s+"
        r"(?:Definition|Theorem|Proposition|Lemma|Corollary|"
        r"Remark|Remarks|Example|Examples)\b",
        re.IGNORECASE,
    )

    exercise_item_pattern = re.compile(
        r"^\d+\s+"
        r"(?:Prove|Show|Let|Suppose|Determine|Compute|Find|"
        r"Give|Construct|Verify)\b",
        re.IGNORECASE,
    )

    toc_section_pattern = re.compile(
        r"^(?P<number>\d{1,2})\s+"
        r"(?P<title>.*?\S)"
        r"(?:\s*\.{2,}\s*|\s+)"
        r"(?P<page>\d+)$"
    )

    def build(
        self,
        blocks: list[DocumentBlock],
    ) -> list[StructuredBlock]:
        if not blocks:
            return []

        toc_start_page = self._find_title_page(
            blocks,
            lambda text: text.casefold() == "contents",
        )

        body_start_page = self._find_title_page(
            blocks,
            lambda text: bool(self.chapter_marker_pattern.fullmatch(text)),
        )

        if body_start_page is None:
            raise ValueError("Could not locate the first body chapter.")

        back_matter_start_page = self._find_title_page(
            blocks,
            lambda text: text.casefold() in {"bibliography", "index"},
            minimum_page=body_start_page,
        )

        toc_sections = self._extract_toc_sections(
            blocks,
            toc_start_page=toc_start_page,
            body_start_page=body_start_page,
        )

        result: list[StructuredBlock] = []

        current_chapter: str | None = None
        current_section: str | None = None
        current_subsection: str | None = None
        expected_section_number = 1

        pending_chapter_label: str | None = None
        pending_chapter_index: int | None = None
        pending_chapter_page: int | None = None

        for block in blocks:
            region = self._classify_region(
                pdf_page=block.pdf_page,
                toc_start_page=toc_start_page,
                body_start_page=body_start_page,
                back_matter_start_page=back_matter_start_page,
            )

            if region != "body":
                heading_kind = None

                if block.block_type == "title":
                    if region == "table_of_contents":
                        heading_kind = "toc_title"
                    elif region == "front_matter":
                        heading_kind = "front_matter_title"
                    else:
                        heading_kind = "back_matter_title"

                result.append(
                    StructuredBlock.from_document_block(
                        block,
                        region=region,
                        heading_kind=heading_kind,
                        is_indexable=False,
                    )
                )
                continue

            text = block.text.strip()

            structured = StructuredBlock.from_document_block(
                block,
                region="body",
                chapter=current_chapter,
                section=current_section,
                subsection=current_subsection,
            )

            if block.block_type != "title":
                pending_chapter_label = None
                pending_chapter_index = None
                pending_chapter_page = None

                result.append(structured)
                continue

            if self.chapter_marker_pattern.fullmatch(text):
                current_chapter = text
                current_section = None
                current_subsection = None
                expected_section_number = 1

                pending_chapter_label = text
                pending_chapter_page = block.pdf_page

                structured.chapter = current_chapter
                structured.section = None
                structured.subsection = None
                structured.heading_kind = "chapter_label"

                result.append(structured)
                pending_chapter_index = len(result) - 1
                continue

            if (
                pending_chapter_label is not None
                and pending_chapter_page == block.pdf_page
                and self._is_chapter_title_candidate(text)
            ):
                current_chapter = f"{pending_chapter_label} {text}"

                structured.chapter = current_chapter
                structured.section = None
                structured.subsection = None
                structured.heading_kind = "chapter_title"

                if pending_chapter_index is not None:
                    result[pending_chapter_index].chapter = current_chapter

                pending_chapter_label = None
                pending_chapter_index = None
                pending_chapter_page = None

                result.append(structured)
                continue

            pending_chapter_label = None
            pending_chapter_index = None
            pending_chapter_page = None

            if self.running_header_pattern.fullmatch(text):
                structured.heading_kind = "running_header"
                structured.is_indexable = False
                result.append(structured)
                continue

            if self.semantic_label_pattern.match(text):
                structured.heading_kind = "semantic_label"
                result.append(structured)
                continue

            if self.exercise_item_pattern.match(text):
                structured.heading_kind = "exercise_item"
                result.append(structured)
                continue

            section_number = self._section_number(text)
            section_key = self._normalize_heading(text)

            if self._is_section_heading(
                block=block,
                section_key=section_key,
                section_number=section_number,
                expected_section_number=expected_section_number,
                toc_sections=toc_sections,
            ):
                current_section = text
                current_subsection = None

                if section_number is not None:
                    expected_section_number = section_number + 1

                structured.chapter = current_chapter
                structured.section = current_section
                structured.subsection = None
                structured.heading_kind = "section"

                result.append(structured)
                continue

            current_subsection = text

            structured.chapter = current_chapter
            structured.section = current_section
            structured.subsection = current_subsection
            structured.heading_kind = "subsection"

            result.append(structured)

        return result

    def _find_title_page(
        self,
        blocks: list[DocumentBlock],
        predicate: Callable[[str], bool],
        minimum_page: int = 1,
    ) -> int | None:
        for block in blocks:
            if block.pdf_page < minimum_page:
                continue

            if block.block_type != "title":
                continue

            if predicate(block.text.strip()):
                return block.pdf_page

        return None

    def _classify_region(
        self,
        *,
        pdf_page: int,
        toc_start_page: int | None,
        body_start_page: int,
        back_matter_start_page: int | None,
    ) -> str:
        if pdf_page < body_start_page:
            if toc_start_page is not None and pdf_page >= toc_start_page:
                return "table_of_contents"

            return "front_matter"

        if back_matter_start_page is not None and pdf_page >= back_matter_start_page:
            return "back_matter"

        return "body"

    def _extract_toc_sections(
        self,
        blocks: list[DocumentBlock],
        *,
        toc_start_page: int | None,
        body_start_page: int,
    ) -> dict[str, set[str]]:
        if toc_start_page is None:
            return {}

        sections: dict[str, set[str]] = {}

        for block in blocks:
            if not (toc_start_page <= block.pdf_page < body_start_page):
                continue

            for raw_line in block.text.splitlines():
                line = raw_line.strip()

                if line.startswith("- "):
                    line = line[2:].strip()

                match = self.toc_section_pattern.fullmatch(line)

                if match is None:
                    continue

                number = match.group("number")
                title = match.group("title").rstrip(". ").strip()
                printed_page = match.group("page")

                heading = self._normalize_heading(f"{number} {title}")
                sections.setdefault(heading, set()).add(printed_page)

        return sections

    def _is_section_heading(
        self,
        *,
        block: DocumentBlock,
        section_key: str,
        section_number: int | None,
        expected_section_number: int,
        toc_sections: dict[str, set[str]],
    ) -> bool:
        # 当目录可用时，目录是正文 section 的权威来源。
        if toc_sections:
            expected_pages = toc_sections.get(section_key)

            if expected_pages is None:
                return False

            if block.printed_page is None:
                return True

            return block.printed_page in expected_pages

        # 没有成功提取目录时，退回顺序编号规则。
        return section_number == expected_section_number

    def _section_number(
        self,
        text: str,
    ) -> int | None:
        match = self.section_heading_pattern.fullmatch(text)

        if match is None:
            return None

        return int(match.group("number"))

    def _is_chapter_title_candidate(
        self,
        text: str,
    ) -> bool:
        if self.running_header_pattern.fullmatch(text):
            return False

        if self.semantic_label_pattern.match(text):
            return False

        if self.exercise_item_pattern.match(text):
            return False

        if self.section_heading_pattern.fullmatch(text):
            return False

        return True

    def _normalize_heading(
        self,
        text: str,
    ) -> str:
        without_dot_leaders = re.sub(
            r"\.{2,}",
            " ",
            text.replace("…", " "),
        )
        return " ".join(without_dot_leaders.split()).casefold()
