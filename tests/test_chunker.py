from src.app.chunking.chunker import Chunker, _to_blocks
from src.app.config.settings import Settings


def test_blocks_track_page_and_section():
    markdown = """# Water Damage
Covered losses.

## Exclusions
Not covered.

<!-- page: 2 -->
Additional exclusions.

## Limits
Coverage limit.
"""

    assert _to_blocks(markdown) == [
        (1, "Water Damage", "paragraph", "Covered losses."),
        (1, "Water Damage > Exclusions", "paragraph", "Not covered."),
        (2, "Water Damage > Exclusions", "paragraph", "Additional exclusions."),
        (2, "Water Damage > Limits", "paragraph", "Coverage limit."),
    ]


def test_table_is_one_block():
    markdown = """# Coverage
| Item | Limit |
| --- | --- |
| Water | $1,000 |

Other details.
"""

    assert _to_blocks(markdown) == [
        (1, "Coverage", "table", "| Item | Limit |\n| --- | --- |\n| Water | $1,000 |"),
        (1, "Coverage", "paragraph", "Other details."),
    ]


def test_never_crosses_heading():
    chunker = Chunker(Settings(chunk_max_chars=100, chunk_overlap=10))
    markdown = """# Water Damage
Damage details.

## Exclusions
Exclusion details.
"""

    chunks = chunker.chunk(markdown, "policy")

    assert [(chunk.section, chunk.text) for chunk in chunks] == [
        ("Water Damage", "Damage details."),
        ("Water Damage > Exclusions", "Exclusion details."),
    ]


def test_table_kept_whole():
    chunker = Chunker(Settings(chunk_max_chars=10))
    table = "| Item | Limit |\n| --- | --- |\n| Water | $1,000 |"

    chunks = chunker.chunk(f"# Coverage\n{table}", "policy")

    assert len(chunks) == 1
    assert chunks[0].text == table
    assert len(chunks[0].text) > 10


def test_pages_and_sections():
    chunker = Chunker(Settings(chunk_max_chars=100))
    table = "| Item | Limit |\n| --- | --- |\n| Water | $1,000 |"

    chunks = chunker.chunk(f"<!-- page: 2 -->\n# Limits\n{table}", "policy")

    assert len(chunks) == 1
    assert chunks[0].page == 2
    assert chunks[0].section == "Limits"
    assert chunks[0].text == table


def test_size_limit():
    max_chars = 18
    overlap = 6
    chunker = Chunker(Settings(chunk_max_chars=max_chars, chunk_overlap=overlap))
    markdown = "# Coverage\nAlpha one. Bravo two. Charlie three. Delta four."

    chunks = chunker.chunk(markdown, "policy")

    assert len(chunks) > 1
    assert all(len(chunk.text) <= max_chars + overlap for chunk in chunks)


def test_long_paragraph_splits_at_sentence_boundaries():
    chunker = Chunker(Settings(chunk_max_chars=12, chunk_overlap=0))

    chunks = chunker.chunk("# Coverage\nOne. Two. Three. Four.", "policy")

    assert [chunk.text for chunk in chunks] == ["One. Two.", "Three. Four."]


def test_overlap_within_section_only():
    chunker = Chunker(Settings(chunk_max_chars=20, chunk_overlap=10))
    markdown = """# Water Damage
Alpha one. Bravo two. Charlie three.

## Exclusions
Not covered.
"""

    chunks = chunker.chunk(markdown, "policy")
    water_chunks = [chunk for chunk in chunks if chunk.section == "Water Damage"]
    exclusion_chunks = [chunk for chunk in chunks if chunk.section != "Water Damage"]

    assert len(water_chunks) > 1
    assert water_chunks[1].text.startswith("one.")
    assert [chunk.text for chunk in exclusion_chunks] == ["Not covered."]


def test_ids_stable_and_citation():
    chunker = Chunker(Settings(chunk_max_chars=100, chunk_overlap=10))
    markdown = "# Limits\nCoverage details."

    first_run = chunker.chunk(markdown, "policy")
    second_run = chunker.chunk(markdown, "policy")

    assert [chunk.chunk_id for chunk in first_run] == [
        chunk.chunk_id for chunk in second_run
    ]
    assert first_run[0].citation == "policy - 1 - Limits"
