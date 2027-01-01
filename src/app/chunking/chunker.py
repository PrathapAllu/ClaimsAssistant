import re
from typing import Literal

from pydantic import BaseModel

from src.app.config.settings import Settings


def _to_blocks(markdown: str) -> list[tuple[int, str, str, str]]:
    blocks: list[tuple[int, str, str, str]] = []
    page = 1
    sections: list[str] = []
    block_kind: Literal["paragraph", "table"] | None = None
    block_lines: list[str] = []

    def flush_block() -> None:
        if not block_lines or block_kind is None:
            return

        separator = "\n" if block_kind == "table" else " "
        blocks.append((page, " > ".join(sections), block_kind, separator.join(block_lines)))
        block_lines.clear()

    for line in markdown.splitlines():
        line = line.strip()
        page_match = re.fullmatch(r"<!--\s*page:\s*(\d+)\s*-->", line)
        if page_match:
            flush_block()
            page = int(page_match.group(1))
        elif line.startswith("#"):
            flush_block()
            level = len(line) - len(line.lstrip("#"))
            heading = line[level:].strip()
            sections = sections[: level - 1]
            sections.append(heading)
        elif not line:
            flush_block()
            block_kind = None
        elif line.startswith("|"):
            if block_kind != "table":
                flush_block()
                block_kind = "table"
            block_lines.append(line)
        else:
            if block_kind != "paragraph":
                flush_block()
                block_kind = "paragraph"
            block_lines.append(line)

    flush_block()
    return blocks


def _overlap_prefix(text: str, overlap_chars: int) -> str:
    suffix_length = overlap_chars - 1
    if suffix_length <= 0:
        return ""

    start = max(0, len(text) - suffix_length)
    suffix = text[start:]
    if start and not text[start - 1].isspace():
        boundary = re.search(r"\s", suffix)
        if boundary is None:
            return ""
        suffix = suffix[boundary.end():]

    suffix = suffix.strip()
    return f"{suffix} " if suffix else ""


class Chunker:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def chunk(self, markdown: str, doc_id: str) -> list["Chunk"]:
        max_chars = self.settings.chunk_max_chars
        if max_chars <= 0:
            raise ValueError("chunk_max_chars must be positive")
        overlap_chars = self.settings.chunk_overlap
        if overlap_chars < 0:
            raise ValueError("chunk_overlap cannot be negative")

        chunks: list[Chunk] = []
        current_texts: list[str] = []
        current_page = 1
        current_section = ""
        current_overlap_length = 0
        current_last_kind: str | None = None
        pending_overlap = ""
        pending_section = ""

        def flush_chunk(carry_overlap: bool = False) -> None:
            nonlocal current_overlap_length, pending_overlap, pending_section
            if not current_texts:
                return

            text = "\n\n".join(current_texts)
            index = len(chunks) + 1
            chunks.append(
                Chunk(
                    chunk_id=f"{doc_id}-{index:03d}",
                    document_id=doc_id,
                    page=current_page,
                    section=current_section,
                    text=text,
                )
            )
            pending_overlap = (
                _overlap_prefix(text, overlap_chars)
                if carry_overlap and current_last_kind == "paragraph"
                else ""
            )
            pending_section = current_section
            current_texts.clear()
            current_overlap_length = 0

        def add_text(page: int, section: str, kind: str, text: str) -> None:
            nonlocal current_page, current_section, current_last_kind
            nonlocal current_overlap_length, pending_overlap, pending_section

            if current_texts and section != current_section:
                flush_chunk()
                pending_overlap = ""

            candidate = "\n\n".join([*current_texts, text])
            if current_texts and len(candidate) > max_chars + current_overlap_length:
                flush_chunk(carry_overlap=kind == "paragraph")

            if not current_texts:
                current_page = page
                current_section = section
                if kind == "paragraph" and pending_section == section and pending_overlap:
                    current_texts.append(f"{pending_overlap}{text}")
                    current_overlap_length = len(pending_overlap)
                else:
                    current_texts.append(text)
                    current_overlap_length = 0
                pending_overlap = ""
                pending_section = ""
            else:
                current_texts.append(text)
            current_last_kind = kind

        for page, section, kind, text in _to_blocks(markdown):
            if kind != "paragraph" or len(text) <= max_chars:
                add_text(page, section, kind, text)
                continue

            sentences = re.split(r"(?<=[.!?])\s+", text)
            paragraph_part = ""
            for sentence in sentences:
                candidate = f"{paragraph_part} {sentence}".strip()
                if paragraph_part and len(candidate) > max_chars:
                    add_text(page, section, kind, paragraph_part)
                    paragraph_part = sentence
                else:
                    paragraph_part = candidate
            if paragraph_part:
                add_text(page, section, kind, paragraph_part)

        flush_chunk()
        return chunks


class Chunk(BaseModel):
    chunk_id: str
    document_id: str
    page: int
    section: str
    text: str

    @property
    def citation(self) -> str:
        return f"{self.document_id} - {self.page} - {self.section}"

    @property
    def embed_text(self) -> str:
        return f"{self.section}\n{self.text}"