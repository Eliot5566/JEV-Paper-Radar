"""The leaderboard page is built from the measured tables and must not go stale."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_leaderboard", ROOT / "scripts/build_leaderboard.py")
board = importlib.util.module_from_spec(spec)
spec.loader.exec_module(board)


def test_committed_page_matches_the_results():
    expected = board.build(board.RESULTS.read_text(encoding="utf-8"))
    assert board.OUT.read_text(encoding="utf-8") == expected, "run python scripts/build_leaderboard.py"


def test_every_measured_row_is_on_the_page():
    markdown = board.RESULTS.read_text(encoding="utf-8")
    page = board.build(markdown)
    for table in (board.leave_one_out(markdown), board.three_way(markdown)):
        for row in table[1:]:
            assert board.inline(row[2]) in page


def test_rows_are_ranked_by_recall():
    markdown = "\n".join([
        "| Model | How the reviewer stops | Recall (95% CI) | Work saved (WSS) |",
        "|---|---|--:|--:|",
        "| A | fixed | 90.0% (1–2) | 50% |",
        "| B | fixed | 99.0% (1–2) | 10% |",
        "| C | fixed | 99.0% (1–2) | 20% |",
    ])
    html = board.render_table(board.leave_one_out(markdown), sort_cols=(2, 3))
    assert html.index(">C<") < html.index(">B<") < html.index(">A<")
