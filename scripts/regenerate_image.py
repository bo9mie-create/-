#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont


@dataclass(frozen=True)
class ImageConfig:
    width: int
    height: int
    background_color: str
    accent_color: str
    text_color: str
    title: str
    subtitle: str
    font_size_title: int
    font_size_subtitle: int
    padding: int
    output_path: str


def _load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _as_config(raw: dict[str, Any]) -> ImageConfig:
    return ImageConfig(
        width=int(raw["width"]),
        height=int(raw["height"]),
        background_color=str(raw["background_color"]),
        accent_color=str(raw["accent_color"]),
        text_color=str(raw["text_color"]),
        title=str(raw["title"]),
        subtitle=str(raw["subtitle"]),
        font_size_title=int(raw["font_size_title"]),
        font_size_subtitle=int(raw["font_size_subtitle"]),
        padding=int(raw["padding"]),
        output_path=str(raw["output_path"]),
    )


def _pick_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        os.environ.get("FONT_PATH"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for p in candidates:
        if not p:
            continue
        try:
            return ImageFont.truetype(p, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def _text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont) -> tuple[int, int]:
    bbox = draw.multiline_textbbox((0, 0), text, font=font, spacing=10)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def generate(cfg: ImageConfig, root: Path) -> Path:
    out_path = (root / cfg.output_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    img = Image.new("RGB", (cfg.width, cfg.height), cfg.background_color)
    draw = ImageDraw.Draw(img)

    # Accent bar
    bar_h = max(10, cfg.height // 90)
    draw.rectangle([0, 0, cfg.width, bar_h], fill=cfg.accent_color)

    title_font = _pick_font(cfg.font_size_title)
    subtitle_font = _pick_font(cfg.font_size_subtitle)

    title_w, title_h = _text_size(draw, cfg.title, title_font)
    subtitle_w, subtitle_h = _text_size(draw, cfg.subtitle, subtitle_font)

    total_h = title_h + 24 + subtitle_h
    x0 = cfg.padding
    y0 = (cfg.height - total_h) // 2

    draw.multiline_text((x0, y0), cfg.title, font=title_font, fill=cfg.text_color, spacing=10)
    draw.multiline_text(
        (x0, y0 + title_h + 24),
        cfg.subtitle,
        font=subtitle_font,
        fill=cfg.text_color,
        spacing=10,
    )

    # Simple corner mark
    mark = max(18, cfg.width // 80)
    draw.rectangle(
        [cfg.width - cfg.padding, cfg.height - cfg.padding, cfg.width - cfg.padding + mark, cfg.height - cfg.padding + mark],
        fill=cfg.accent_color,
    )

    img.save(out_path, format="PNG", optimize=True)
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Regenerate an image from a JSON config.")
    parser.add_argument("--config", default="image_config.json", help="Path to config JSON (default: image_config.json)")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    cfg_path = (root / args.config).resolve()
    raw = _load_json(cfg_path)
    cfg = _as_config(raw)
    out_path = generate(cfg, root=root)
    print(str(out_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
