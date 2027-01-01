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


def test_chunks_start_at_section_changes_and_keep_first_page():
    chunker = Chunker(Settings(chunk_max_chars=100))
    markdown = """# Coverage
Covered loss.

<!-- page: 2 -->
Additional details.

## Limits
Maximum payout.
"""

    chunks = chunker.chunk(markdown, "policy")

    assert [(chunk.chunk_id, chunk.page, chunk.section, chunk.text) for chunk in chunks] == [
        ("policy-001", 1, "Coverage", "Covered loss.\n\nAdditional details."),
        ("policy-002", 2, "Coverage > Limits", "Maximum payout."),
    ]


def test_chunk_starts_new_chunk_before_exceeding_limit():
    chunker = Chunker(Settings(chunk_max_chars=11))
    markdown = """# Coverage
Alpha.

<!-- page: 2 -->
Beta.
"""

    chunks = chunker.chunk(markdown, "policy")

    assert [(chunk.page, chunk.text) for chunk in chunks] == [
        (1, "Alpha."),
        (2, "Beta."),
    ]
    assert [chunk.chunk_id for chunk in chunks] == ["policy-001", "policy-002"]


def test_long_paragraph_splits_at_sentence_boundaries():
    chunker = Chunker(Settings(chunk_max_chars=12))

    chunks = chunker.chunk("# Coverage\nOne. Two. Three. Four.", "policy")

    assert [chunk.text for chunk in chunks] == ["One. Two.", "Three. Four."]
    assert all(len(chunk.text) <= 12 for chunk in chunks)


def test_long_table_stays_whole():
    chunker = Chunker(Settings(chunk_max_chars=10))
    table = "| Item | Limit |\n| --- | --- |\n| Water | $1,000 |"

    chunks = chunker.chunk(f"# Coverage\n{table}", "policy")

    assert len(chunks) == 1
    assert chunks[0].text == table
    assert len(chunks[0].text) > 10
