"""Render docs/demo-agent.gif: a coding agent asking Paper Radar what to read today.

The paper list is real: it is what the `radar_today` MCP tool returns for the public
Agents radar, computed from the decisions committed in data/public/agents/. The
terminal around it is drawn, not recorded, so the GIF does not imitate any one
agent's interface. Needs Pillow and ffmpeg (maintainer tool, not a runtime dependency).

    python scripts/make_demo_gif.py [--day 2026-12-16]
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from paper_radar import mcp_server  # noqa: E402
from paper_radar.config import load_config  # noqa: E402
from paper_radar.pipeline import rebuild_site  # noqa: E402
from paper_radar.store import Store  # noqa: E402

W, H, PAD, SIZE, LINE = 1200, 680, 28, 19, 30
BG, FG, DIM, GREEN, BLUE, ORANGE = "#14201b", "#e8ede9", "#8a9a91", "#7fd39a", "#8cc4ff", "#f0b37e"
FONT = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf"
BOLD = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf"


def real_picks(day: str | None) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        config = load_config(ROOT / "radars/agents.toml")
        config.base_dir = ROOT
        config.output.site_dir = str(Path(tmp) / "site")
        rebuild_site(config, Store(config.data_path))
        feed = (Path(tmp) / "site/feed.xml").read_text(encoding="utf-8")
    result = mcp_server.radar_today("agents", limit=50, must_read_only=True, fetch=lambda url: feed)
    if day and result["date"] != day:
        raise SystemExit(f"latest committed day is {result['date']}, not {day}")
    return result


def script(picks: dict) -> list[tuple[list[tuple[str, str, bool]], int]]:
    """A list of (lines, hold-in-frames); each line is (text, colour, bold)."""
    frames, screen = [], []

    def show(hold):
        frames.append((list(screen), hold))

    def type_line(prefix, text, colour, prefix_colour=GREEN):
        for i in range(0, len(text) + 1, 3):
            frames.append((screen + [(prefix + text[:i], colour, False, prefix, prefix_colour)], 1))
        screen.append((prefix + text, colour, False, prefix, prefix_colour))

    type_line("$ ", "codex mcp add paper-radar -- uvx --from paper-radar paper-radar mcp", FG)
    show(10)
    screen.append(("", FG, False))
    type_line("> ", "What are today's must-read papers on LLM agents?", FG, BLUE)
    show(8)
    screen.append(("  calling paper-radar.radar_today(radar=\"agents\", must_read_only=true)", DIM, False))
    show(12)
    screen.append(("", FG, False))
    screen.append((f"  {picks['title']} · {picks['date']} · {picks['count']} must-read", ORANGE, True))
    show(4)
    for paper in picks["papers"][:6]:
        title = paper["title"] if len(paper["title"]) <= 66 else paper["title"][:65] + "…"
        screen.append((f"  {round(paper['relevance'] * 100):>3}%  {title}", FG, False))
        why = paper["why"].split(",")[0].strip()
        screen.append((f"        {why} · {paper['url'].replace('https://', '')}", DIM, False))
        show(3)
    screen.append(("", FG, False))
    screen.append(("  No key needed. Real picks from the public Agents radar.", GREEN, False))
    show(60)
    return frames


def draw(lines) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    regular, bold = ImageFont.truetype(FONT, SIZE), ImageFont.truetype(BOLD, SIZE)
    for i, colour in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        d.ellipse((PAD + i * 22, 16, PAD + i * 22 + 12, 28), fill=colour)
    y = 52
    for line in lines:
        text, colour, is_bold = line[:3]
        x = PAD
        if len(line) == 5:  # a prompt in its own colour
            prefix, prefix_colour = line[3], line[4]
            d.text((x, y), prefix, fill=prefix_colour, font=bold)
            x += d.textlength(prefix, font=bold)
            text = text[len(prefix):]
        d.text((x, y), text, fill=colour, font=bold if is_bold else regular)
        y += LINE
    return img


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--day", help="fail unless the latest committed day is this one")
    parser.add_argument("--out", type=Path, default=ROOT / "docs/demo-agent.gif")
    args = parser.parse_args()
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg is required")
    picks = real_picks(args.day)
    with tempfile.TemporaryDirectory() as tmp:
        n = 0
        for lines, hold in script(picks):
            image = draw(lines)
            for _ in range(hold):
                image.save(Path(tmp) / f"f{n:05d}.png")
                n += 1
        palette = Path(tmp) / "palette.png"
        frames = str(Path(tmp) / "f%05d.png")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "20", "-i", frames,
                        "-vf", "palettegen=max_colors=32", str(palette)], check=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "20", "-i", frames, "-i", str(palette),
                        "-lavfi", "paletteuse=dither=none", "-loop", "0", str(args.out)], check=True)
    print(f"{args.out} ({args.out.stat().st_size // 1024} KB, {picks['date']}, {n} frames)")


if __name__ == "__main__":
    main()
