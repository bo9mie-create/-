#!/usr/bin/env python3
from __future__ import annotations

import argparse
import glob
import os
from dataclasses import dataclass
from typing import Iterable, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont


@dataclass(frozen=True)
class Rect:
    x0: int
    y0: int
    x1: int
    y1: int

    @property
    def w(self) -> int:
        return max(0, self.x1 - self.x0)

    @property
    def h(self) -> int:
        return max(0, self.y1 - self.y0)


def clamp8(x: float) -> int:
    return int(max(0, min(255, round(x))))


def avg_rgb(img: Image.Image) -> Tuple[int, int, int]:
    # img should be RGB or RGBA
    rgb = img.convert("RGB")
    pixels = list(rgb.getdata())
    if not pixels:
        return (0, 0, 0)
    r = sum(p[0] for p in pixels) / len(pixels)
    g = sum(p[1] for p in pixels) / len(pixels)
    b = sum(p[2] for p in pixels) / len(pixels)
    return (clamp8(r), clamp8(g), clamp8(b))


def lerp(a: int, b: int, t: float) -> int:
    return clamp8(a + (b - a) * t)


def make_vertical_gradient(size: Tuple[int, int], top: Tuple[int, int, int], bottom: Tuple[int, int, int]) -> Image.Image:
    w, h = size
    grad = Image.new("RGB", (w, h), top)
    if h <= 1:
        return grad
    px = grad.load()
    for y in range(h):
        t = y / (h - 1)
        c = (lerp(top[0], bottom[0], t), lerp(top[1], bottom[1], t), lerp(top[2], bottom[2], t))
        for x in range(w):
            px[x, y] = c
    return grad


def discover_korean_font_paths() -> list[str]:
    patterns = [
        "/usr/share/fonts/**/*NotoSansCJK*Bold*.ttc",
        "/usr/share/fonts/**/*NotoSansCJK*Bold*.otf",
        "/usr/share/fonts/**/*NotoSansKR*Bold*.otf",
        "/usr/share/fonts/**/*NotoSansKR*Bold*.ttf",
        "/usr/share/fonts/**/*Nanum*Bold*.ttf",
        "/usr/share/fonts/**/*Nanum*B*.ttf",
        "/usr/share/fonts/truetype/nanum/*.ttf",
        "/usr/share/fonts/truetype/noto/*.ttf",
        "/usr/share/fonts/opentype/noto/*.otf",
    ]
    out: list[str] = []
    seen = set()
    for pat in patterns:
        for p in glob.glob(pat, recursive=True):
            if os.path.isfile(p) and p not in seen:
                out.append(p)
                seen.add(p)
    return out


def load_font(size: int, font_paths: Iterable[str]) -> ImageFont.FreeTypeFont:
    last_err: Optional[Exception] = None
    for p in font_paths:
        try:
            return ImageFont.truetype(p, size=size)
        except Exception as e:
            last_err = e
            continue
    # Fallback (may not support Korean; still lets script run)
    if last_err is not None:
        # noqa: B904 - keep original exception context for debugging
        raise RuntimeError(
            "한국어 폰트를 찾지 못했습니다. Noto/Nanum 폰트를 설치한 뒤 다시 실행해 주세요."
        ) from last_err
    raise RuntimeError("폰트를 로드할 수 없습니다.")


def fit_font(draw: ImageDraw.ImageDraw, text: str, box: Rect, font_paths: list[str]) -> ImageFont.FreeTypeFont:
    max_size = max(10, int(box.h * 0.80))
    min_size = 10
    pad_x = int(box.w * 0.04)
    pad_y = int(box.h * 0.10)
    target_w = max(1, box.w - 2 * pad_x)
    target_h = max(1, box.h - 2 * pad_y)

    for sz in range(max_size, min_size - 1, -1):
        font = load_font(sz, font_paths)
        left, top, right, bottom = draw.textbbox((0, 0), text, font=font, stroke_width=max(1, int(sz * 0.08)))
        tw = right - left
        th = bottom - top
        if tw <= target_w and th <= target_h:
            return font

    return load_font(min_size, font_paths)


def main() -> int:
    ap = argparse.ArgumentParser(description="이미지 상단 제목 텍스트를 교체합니다.")
    ap.add_argument("--in", dest="in_path", required=True, help="입력 이미지 경로")
    ap.add_argument("--out", dest="out_path", required=True, help="출력 이미지 경로")
    ap.add_argument("--text", default="월곶신협 총회안내", help="바꿀 제목 텍스트")
    args = ap.parse_args()

    img = Image.open(args.in_path).convert("RGBA")
    w, h = img.size

    # 상단 제목 밴드(기존 텍스트) 영역: 템플릿 기준 비율로 잡습니다.
    band = Rect(
        x0=int(w * 0.08),
        y0=int(h * 0.03),
        x1=int(w * 0.92),
        y1=int(h * 0.165),
    )

    # 밴드 배경색(그라데이션) 추정: 텍스트가 없는 좌측 영역에서 위/아래 샘플.
    sample_left = Rect(int(w * 0.09), int(h * 0.04), int(w * 0.16), int(h * 0.09))
    sample_right = Rect(int(w * 0.09), int(h * 0.11), int(w * 0.16), int(h * 0.155))

    top_rgb = avg_rgb(img.crop((sample_left.x0, sample_left.y0, sample_left.x1, sample_left.y1)))
    bottom_rgb = avg_rgb(img.crop((sample_right.x0, sample_right.y0, sample_right.x1, sample_right.y1)))

    grad = make_vertical_gradient((band.w, band.h), top_rgb, bottom_rgb).convert("RGBA")
    img.alpha_composite(grad, dest=(band.x0, band.y0))

    draw = ImageDraw.Draw(img)

    font_paths = discover_korean_font_paths()
    font = fit_font(draw, args.text, band, font_paths)

    stroke_w = max(2, int(min(w, h) * 0.006))
    stroke_fill = (clamp8(top_rgb[0] * 0.55), clamp8(top_rgb[1] * 0.55), clamp8(top_rgb[2] * 0.55), 255)
    fill = (255, 255, 255, 255)

    # 텍스트 중앙 정렬
    bbox = draw.textbbox((0, 0), args.text, font=font, stroke_width=stroke_w)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = band.x0 + (band.w - tw) // 2
    ty = band.y0 + (band.h - th) // 2 - int(band.h * 0.02)

    draw.text(
        (tx, ty),
        args.text,
        font=font,
        fill=fill,
        stroke_width=stroke_w,
        stroke_fill=stroke_fill,
    )

    os.makedirs(os.path.dirname(os.path.abspath(args.out_path)) or ".", exist_ok=True)
    img.save(args.out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
