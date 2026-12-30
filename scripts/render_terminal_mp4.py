#!/usr/bin/env python3
"""Render a terminal typescript or plain log as a short mp4.

Uses ffmpeg and a monospace TTF. No extra Python packages.

Usage:
  python scripts/render_terminal_mp4.py factory-evidence/smoke.log factory-evidence/smoke.mp4
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b].*?\x07|\x1b.")
FONT_CANDIDATES = [
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"),
    Path("/usr/share/fonts/truetype/noto/NotoSansMono-Regular.ttf"),
]


def find_font() -> Path:
    for path in FONT_CANDIDATES:
        if path.is_file():
            return path
    raise SystemExit("no monospace TTF found for terminal recording")


def clean_log(text: str) -> list[str]:
    text = ANSI.sub("", text.replace("\r\n", "\n").replace("\r", "\n"))
    lines = []
    for raw in text.splitlines():
        line = raw.replace("\t", "    ")
        if line.startswith("Script started") or line.startswith("Script done"):
            continue
        lines.append(line[:110])
    return lines or ["(empty recording)"]


def pages(lines: list[str], rows: int = 28) -> list[list[str]]:
    return [lines[i : i + rows] for i in range(0, len(lines), rows)]


def render_page(ffmpeg: str, font: Path, text: str, dest: Path, seconds: float) -> None:
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt", delete=False) as handle:
        handle.write(text)
        textfile = handle.name
    try:
        cmd = [
            ffmpeg,
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color=c=0x0d1117:s=1100x720:d={seconds}",
            "-vf",
            (
                f"drawtext=fontfile={font}:textfile={textfile}:fontsize=15:"
                "fontcolor=0xe6edf3:x=18:y=18:line_spacing=6"
            ),
            "-pix_fmt",
            "yuv420p",
            "-an",
            str(dest),
        ]
        subprocess.run(cmd, check=True, capture_output=True)
    finally:
        Path(textfile).unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log")
    parser.add_argument("mp4")
    parser.add_argument("--seconds-per-page", type=float, default=1.6)
    args = parser.parse_args()

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("ffmpeg is not installed", file=sys.stderr)
        return 1

    log_path = Path(args.log)
    out_path = Path(args.mp4)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    font = find_font()
    chunks = pages(clean_log(log_path.read_text(encoding="utf-8", errors="replace")))

    with tempfile.TemporaryDirectory(prefix="agentdream-mp4-") as tmp:
        tmp_path = Path(tmp)
        concat = tmp_path / "concat.txt"
        parts = []
        for index, chunk in enumerate(chunks):
            part = tmp_path / f"p{index:03d}.mp4"
            render_page(ffmpeg, font, "\n".join(chunk), part, args.seconds_per_page)
            parts.append(part)
        concat.write_text("".join(f"file '{part}'\n" for part in parts), encoding="utf-8")
        subprocess.run(
            [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", str(out_path)],
            check=True,
            capture_output=True,
        )

    size = out_path.stat().st_size
    print(f"wrote {out_path} ({size} bytes, {len(chunks)} page(s))")
    if size > 10 * 1024 * 1024:
        print("recording is larger than 10 MB", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
