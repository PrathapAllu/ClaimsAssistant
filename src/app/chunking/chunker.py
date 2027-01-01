import re
from typing import Literal
from pydantic import BaseModel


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