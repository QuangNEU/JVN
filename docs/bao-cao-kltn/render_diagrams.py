"""Extract all Mermaid diagrams from the thesis Markdown chapters and render them to PNGs.

Uses kroki.io (POST /mermaid/png) with mermaid.ink fallback, then verifies each PNG with Pillow.
"""

from __future__ import annotations

import base64
import hashlib
import re
from pathlib import Path
import requests
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent
IMAGES_DIR = BASE_DIR / "images"
CHAPTER_FILES = [
    "02-chuong-2-phan-tich-yeu-cau.md",
    "03-chuong-3-thiet-ke-he-thong.md",
    "04-chuong-4-trien-khai.md",
]

MERMAID_BLOCK_RE = re.compile(
    r"```mermaid\r?\n(.*?)\r?\n```\s*(?:\r?\n)+\*Hình\s+([\d.]+)\.",
    re.DOTALL,
)


def diagram_filename(fig_num: str) -> str:
    return f"hinh-{fig_num.replace('.', '-')}.png"


def render_via_kroki(mermaid_code: str) -> bytes:
    resp = requests.post(
        "https://kroki.io/mermaid/png",
        data=mermaid_code.encode("utf-8"),
        headers={"Content-Type": "text/plain; charset=utf-8"},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.content


def render_via_mermaid_ink(mermaid_code: str) -> bytes:
    encoded = base64.urlsafe_b64encode(mermaid_code.encode("utf-8")).decode("ascii")
    resp = requests.get(
        f"https://mermaid.ink/img/{encoded}?type=png&bgColor=white&scale=2",
        timeout=30,
    )
    resp.raise_for_status()
    return resp.content


def main() -> None:
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    rendered = 0

    for fname in CHAPTER_FILES:
        text = (BASE_DIR / fname).read_text(encoding="utf-8")
        for match in MERMAID_BLOCK_RE.finditer(text):
            code = match.group(1).strip()
            fig_num = match.group(2).strip()
            out_path = IMAGES_DIR / diagram_filename(fig_num)
            if out_path.exists() and out_path.stat().st_size > 1000:
                print(f"Skipping existing Hình {fig_num} -> {out_path.name}")
                rendered += 1
                continue

            try:
                png_bytes = render_via_kroki(code)
                provider = "kroki.io"
            except Exception as exc:
                print(f"kroki.io failed for Hình {fig_num} ({exc}); trying mermaid.ink...")
                png_bytes = render_via_mermaid_ink(code)
                provider = "mermaid.ink"

            out_path.write_bytes(png_bytes)
            with Image.open(out_path) as img:
                w, h = img.size
            print(f"Rendered Hình {fig_num} -> {out_path.name} ({w}x{h}px, {len(png_bytes):,} bytes via {provider})")
            rendered += 1

    print(f"Done: rendered {rendered} diagrams into {IMAGES_DIR}")


if __name__ == "__main__":
    main()
