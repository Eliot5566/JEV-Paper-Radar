"""Build the screening leaderboard page from the committed benchmark results.

The numbers are read from benchmarks/clef_tar_2019/results.stopping.md, never typed
here, so the page cannot drift from the measured tables. Run it after a benchmark
result changes; a test fails when the committed page is out of date.

    python scripts/build_leaderboard.py
"""

from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "benchmarks/clef_tar_2019/results.stopping.md"
OUT = ROOT / "showcase/leaderboard/index.html"
REPO = "https://github.com/Eliot5566/paper-radar"
RESULTS_URL = f"{REPO}/blob/main/benchmarks/clef_tar_2019/results.stopping.md"


def tables(markdown: str) -> list[list[list[str]]]:
    """Every pipe table in the file, as rows of cells, header first, separator dropped."""
    found, current = [], []
    for line in markdown.splitlines() + [""]:
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                current.append(cells)
        elif current:
            found.append(current)
            current = []
    return found


def inline(text: str) -> str:
    """The little markdown the tables use: **bold** and `code`."""
    text = html.escape(text.replace("**", "\0"))
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    parts = text.split("\0")
    return "".join(f"<strong>{p}</strong>" if i % 2 else p for i, p in enumerate(parts))


def number(cell: str) -> float:
    match = re.search(r"\d+(\.\d+)?", cell.replace("*", ""))
    return float(match.group()) if match else float("-inf")


def leave_one_out(markdown: str) -> list[list[str]]:
    for table in tables(markdown):
        if table[0][:3] == ["Model", "How the reviewer stops", "Recall (95% CI)"]:
            return table
    raise ValueError("leave-one-review-out table not found in results.stopping.md")


def three_way(markdown: str) -> list[list[str]]:
    for table in tables(markdown):
        if table[0][0] == "Model" and table[0][1].startswith("Fixed threshold"):
            return table
    raise ValueError("eight-review comparison table not found in results.stopping.md")


def render_table(table: list[list[str]], sort_cols: tuple[int, ...]) -> str:
    head, rows = table[0], table[1:]
    rows = sorted(rows, key=lambda r: tuple(-number(r[c]) for c in sort_cols))
    out = ["<table><thead><tr><th>#</th>" + "".join(f"<th>{inline(h)}</th>" for h in head) + "</tr></thead><tbody>"]
    for rank, row in enumerate(rows, 1):
        out.append(f"<tr><td>{rank}</td>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>")
    out.append("</tbody></table>")
    return "".join(out)


CSS = """
:root{--paper:#f6f5ef;--white:#fffefb;--ink:#172c24;--muted:#63716a;--green:#214e3b;--line:#dce2d7}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
.wrap{max-width:1040px;margin:0 auto;padding:32px 20px 64px}a{color:var(--green)}
h1{font-size:34px;line-height:1.15;margin:8px 0 12px;letter-spacing:-.02em}h2{font-size:21px;margin:40px 0 8px}
.lead{font-size:18px;color:var(--muted);max-width:760px}.eyebrow{text-transform:uppercase;letter-spacing:.08em;font-size:13px;color:var(--muted);margin:0}
.scroll{overflow-x:auto;border:1px solid var(--line);border-radius:14px;background:var(--white)}
table{border-collapse:collapse;width:100%;font-size:15px}th,td{padding:10px 12px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}
th{font-size:13px;color:var(--muted);font-weight:600}tbody tr:last-child td{border-bottom:0}
td:nth-child(n+4){font-variant-numeric:tabular-nums}code{font-size:13px}
ol,ul{padding-left:22px}li{margin:4px 0}.fine{color:var(--muted);font-size:14px}
pre{background:var(--white);border:1px solid var(--line);border-radius:12px;padding:14px;overflow-x:auto;font-size:13px}
"""


def build(markdown: str) -> str:
    loo = render_table(leave_one_out(markdown), sort_cols=(2, 3))
    dev = render_table(three_way(markdown), sort_cols=(2, 1))
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Which LLM screens systematic-review records best? Recall and work saved on twelve Cochrane reviews, nothing tuned on the review being scored.">
<title>Screening leaderboard · Paper Radar</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<p class="eyebrow"><a href="../">Paper Radar</a> · benchmark</p>
<h1>Which model screens a systematic review best?</h1>
<p class="lead">Recall of the studies Cochrane reviewers included, and how much reading each model saved, on 27,889 records from twelve CLEF TAR 2019 reviews. The threshold or stopping rule is always chosen on the other eleven reviews, so no number here was tuned on the review it scores.</p>

<h2>Twelve reviews, leave one review out</h2>
<p class="fine">Ranked by recall, then work saved (WSS). A team screening a new review can expect numbers like these, not the per-review optimum.</p>
<div class="scroll">{loo}</div>

<h2>Eight development reviews, three models</h2>
<p class="fine">Gemini Decision 1 did not finish the four large held-out reviews on the free tier, so this smaller comparison includes it. Ranked by stopping-rule recall.</p>
<div class="scroll">{dev}</div>

<h2>How to read it</h2>
<ul>
<li><strong>Recall</strong>: share of the studies the reviewers included that the model kept. Below 95% is usually not acceptable for a systematic review.</li>
<li><strong>WSS</strong> (work saved over sampling): share of records a reviewer no longer has to read.</li>
<li><strong>Fixed threshold</strong> keeps every record above one score. <strong>Ranked reading + stopping rule</strong> reads in score order and stops after a run of irrelevant records, which is what <code>paper-radar screen --progress</code> does.</li>
<li>One run per model. Predictions made before each run, including the wrong ones, are in <a href="{REPO}/blob/main/benchmarks/clef_tar_2019/PREREGISTRATION.md">PREREGISTRATION.md</a>.</li>
</ul>

<h2>Add a model</h2>
<ol>
<li>Score the records with your model (<code>--backend</code> is <code>openrouter</code>, <code>claude</code>, <code>gemini</code> or <code>typesafe</code>): <pre>python benchmarks/clef_tar_2019/run.py --backend openrouter --model YOUR-MODEL --criteria v2 --dump dumps/you/v2
python benchmarks/clef_tar_2019/run.py --backend openrouter --model YOUR-MODEL --criteria holdout --dump dumps/you/holdout
python benchmarks/clef_tar_2019/stopping.py dumps/you/v2 dumps/you/holdout --fit-on dumps/you/v2 --label you</pre></li>
<li>Add the row to <a href="{RESULTS_URL}">results.stopping.md</a>, run <code>python scripts/build_leaderboard.py</code>, and open a pull request with the report the scripts wrote.</li>
</ol>
<p class="fine">Source: <a href="{RESULTS_URL}">results.stopping.md</a>, built by <code>scripts/build_leaderboard.py</code>. Dataset: <a href="https://github.com/CLEF-TAR/tar">CLEF eHealth Technology Assisted Reviews</a>.</p>
</div>
</body>
</html>
"""


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(RESULTS.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    print(OUT)


if __name__ == "__main__":
    main()
