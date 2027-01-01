from pathlib import Path
from statistics import median
from pydantic import BaseModel
from pypdf import PdfReader


class Block(BaseModel):
    page: int
    text: str
    is_heading: bool


class PdfParser:
    """ Azure Document Intelligence mimicer """
    def __init__(self, settings) -> None:
        self.settings = settings

    def parse(self, path: Path) -> list[Block]:
        reader = PdfReader(str(path))
        heading_ratio = self.settings.heading_ratio

        page_lines: list[tuple[int, list[tuple[float, str, float]]]] = []
        all_sizes: list[float] = []

        for page_num, page in enumerate(reader.pages, start=1):
            lines_by_y: dict[float, list[tuple[str, float]]] = {}

            def visitor(text, cm, tm, font_dict, font_size) -> None:
                if not text or not text.strip():
                    return
                y = tm[5]
                size = font_size or 0.0
                lines_by_y.setdefault(y, []).append((text, size))
                if size:
                    all_sizes.append(size)

            page.extract_text(visitor_text=visitor)

            lines: list[tuple[float, str, float]] = []
            for y in sorted(lines_by_y.keys(), reverse=True):
                pieces = lines_by_y[y]
                line_text = "".join(t for t, _ in pieces).strip()
                if not line_text:
                    continue
                line_size = max(s for _, s in pieces)
                lines.append((y, line_text, line_size))

            page_lines.append((page_num, lines))

        doc_median = median(all_sizes) if all_sizes else 0.0
        blocks: list[Block] = []

        for page_num, lines in page_lines:
            paragraph: list[str] = []

            for _, line_text, line_size in lines:
                is_heading = doc_median > 0 and line_size >= heading_ratio * doc_median
                if is_heading:
                    if paragraph:
                        blocks.append(Block(page=page_num, text=" ".join(paragraph), is_heading=False))
                        paragraph = []
                    blocks.append(Block(page=page_num, text=line_text, is_heading=True))
                else:
                    paragraph.append(line_text)

            if paragraph:
                blocks.append(Block(page=page_num, text=" ".join(paragraph), is_heading=False))

        return blocks