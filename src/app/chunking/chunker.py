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


class Chunker:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def chunk(self, markdown: str, doc_id: str) -> list["Chunk"]:
        max_chars = self.settings.chunk_max_chars
        if max_chars <= 0:
            raise ValueError("chunk_max_chars must be positive")

        chunks: list[Chunk] = []
        current_texts: list[str] = []
        current_page = 1
        current_section = ""

        def flush_chunk() -> None:
            if not current_texts:
                return

            index = len(chunks) + 1
            chunks.append(
                Chunk(
                    chunk_id=f"{doc_id}-{index:03d}",
                    document_id=doc_id,
                    page=current_page,
                    section=current_section,
                    text="\n\n".join(current_texts),
                )
            )
            current_texts.clear()

        def add_text(page: int, section: str, text: str) -> None:
            nonlocal current_page, current_section

            if current_texts and section != current_section:
                flush_chunk()

            candidate = "\n\n".join([*current_texts, text])
            if current_texts and len(candidate) > max_chars:
                flush_chunk()

            if not current_texts:
                current_page = page
                current_section = section
            current_texts.append(text)

        for page, section, kind, text in _to_blocks(markdown):
            if kind != "paragraph" or len(text) <= max_chars:
                add_text(page, section, text)
                continue

            sentences = re.split(r"(?<=[.!?])\s+", text)
            paragraph_part = ""
            for sentence in sentences:
                candidate = f"{paragraph_part} {sentence}".strip()
                if paragraph_part and len(candidate) > max_chars:
                    add_text(page, section, paragraph_part)
                    paragraph_part = sentence
                else:
                    paragraph_part = candidate
            if paragraph_part:
                add_text(page, section, paragraph_part)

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