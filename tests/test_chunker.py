from src.app.chunking.chunker import _to_blocks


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
