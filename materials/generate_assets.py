#!/usr/bin/env python3
"""生成 12 张原创 SVG 房源示意插画（property-01..12.svg）。

全部为几何矢量绘制，无照片、无第三方素材。奇数编号为建筑外景，偶数编号为室内。
"""
from __future__ import annotations

import math
from pathlib import Path

OUT = Path(__file__).resolve().parent / "assets"

PALETTES = [
    {"sky": ("#20364F", "#E9A57A"), "wall": "#F3E8D8", "wall2": "#E5D2BC", "ink": "#152836",
     "accent": "#C96F4A", "soft": "#D8B48A", "green": "#4F7460", "glass": "#F6DDB8"},
    {"sky": ("#DCE8E6", "#F8F2E5"), "wall": "#F5EDE2", "wall2": "#EAD9C5", "ink": "#263A45",
     "accent": "#2F6F73", "soft": "#D6BC92", "green": "#54735B", "glass": "#BFD7DB"},
    {"sky": ("#24384B", "#D89C7C"), "wall": "#F0E4D2", "wall2": "#DEC8AE", "ink": "#1B2D3A",
     "accent": "#D8A657", "soft": "#C7A478", "green": "#48634F", "glass": "#F1D6AE"},
    {"sky": ("#E8EDEA", "#FAF5EC"), "wall": "#F8F0E4", "wall2": "#EBE0D0", "ink": "#21343D",
     "accent": "#C96F4A", "soft": "#DAC4A6", "green": "#5E7A60", "glass": "#C3D9D8"},
    {"sky": ("#1B3147", "#C78568"), "wall": "#EFE2D0", "wall2": "#E1CAB0", "ink": "#122632",
     "accent": "#C96F4A", "soft": "#D1AE82", "green": "#405A4A", "glass": "#F4D9AF"},
    {"sky": ("#E3ECEC", "#FCF6EA"), "wall": "#F4EBDE", "wall2": "#E8D8C3", "ink": "#243842",
     "accent": "#2F6F73", "soft": "#D9BF98", "green": "#5C7658", "glass": "#C0D7DA"},
]


def exterior(index: int, palette: dict) -> str:
    sky_top, sky_bottom = palette["sky"]
    body = palette["ink"]
    parts = [
        f'<defs><linearGradient id="sky{index}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{sky_top}"/><stop offset="1" stop-color="{sky_bottom}"/>'
        f'</linearGradient>'
        f'<linearGradient id="building{index}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{body}"/><stop offset="1" stop-color="#0d1c27"/>'
        f'</linearGradient></defs>',
        '<rect width="1200" height="800" fill="url(#sky%d)"/>' % index,
        f'<circle cx="{920 - (index % 6) * 55}" cy="{170 + (index % 3) * 25}" r="62" '
        f'fill="{palette["glass"]}" opacity="0.82"/>',
    ]
    # 远处天际线
    x = -40
    while x < 1240:
        h = 90 + ((x * 7 + index * 53) % 150)
        parts.append(
            f'<rect x="{x}" y="{560 - h}" width="{100 + (x % 60)}" height="{h + 60}" '
            f'fill="{body}" opacity="0.18"/>'
        )
        x += 118
    # 地面
    parts.append(f'<rect x="0" y="590" width="1200" height="210" fill="{palette["wall2"]}"/>')
    parts.append(f'<rect x="0" y="590" width="1200" height="18" fill="{body}" opacity="0.34"/>')
    # 主楼体
    bx, bw, by, bh = 140 + (index % 3) * 30, 430, 190 + (index % 2) * 30, 400
    parts.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="10" fill="url(#building{index})"/>')
    parts.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="22" rx="8" fill="#20394b"/>')
    # 侧楼
    sx, sw, sy, sh = bx + bw + 24, 180, 300, 290
    parts.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="8" fill="{body}" opacity="0.86"/>')
    # 窗户
    for row in range(6):
        for col in range(7):
            wx = bx + 34 + col * ((bw - 68) // 7)
            wy = by + 48 + row * 54
            if col in (2, 5) and row not in (4,):
                continue
            lit = (row * 7 + col * 3 + index) % 5 in (0, 1)
            fill = palette["glass"] if lit else f'{palette["wall"]}33'
            parts.append(
                f'<rect x="{wx}" y="{wy}" width="38" height="32" rx="4" fill="{fill}" '
                f'opacity="{0.92 if lit else 1}"/>'
            )
            if lit:
                parts.append(
                    f'<rect x="{wx}" y="{wy + 15}" width="38" height="2" fill="{body}" opacity="0.25"/>'
                )
    for row in range(4):
        for col in range(2):
            parts.append(
                f'<rect x="{sx + 28 + col * 70}" y="{sy + 36 + row * 55}" width="42" height="32" '
                f'rx="4" fill="{palette["glass"]}" opacity="0.62"/>'
            )
    # 阳台
    parts.append(
        f'<rect x="{bx + 130}" y="{by + 140}" width="190" height="78" rx="4" fill="{palette["accent"]}" '
        f'opacity="0.72"/>'
    )
    parts.append(f'<rect x="{bx + 130}" y="{by + 140}" width="190" height="10" fill="{body}" opacity="0.6"/>')
    # 树
    for tree_x, tree_scale in ((bx - 80, 1.0), (bx + bw + 200, 0.75)):
        parts.append(
            f'<rect x="{tree_x - 7}" y="{610 - 150 * tree_scale}" width="14" height="{150 * tree_scale}" '
            f'fill="{body}" opacity="0.75"/>'
        )
        for dx, dy, r in ((-34, -170, 52), (30, -190, 60), (0, -228, 48)):
            parts.append(
                f'<circle cx="{tree_x + dx * tree_scale}" cy="{610 + dy * tree_scale}" '
                f'r="{r * tree_scale}" fill="{palette["green"]}" opacity="0.88"/>'
            )
    # 步道和前景
    parts.append(
        f'<path d="M {bx + 120} 800 L {bx + 250} 610 L {bx + 340} 610 L {bx + 380} 800 Z" '
        f'fill="{palette["wall"]}" opacity="0.72"/>'
    )
    parts.append(f'<rect x="0" y="740" width="1200" height="8" fill="{body}" opacity="0.16"/>')
    parts.append(f'<rect x="80" y="640" width="120" height="92" rx="8" fill="{palette["accent"]}" opacity="0.55"/>')
    parts.append(f'<rect x="900" y="652" width="180" height="80" rx="8" fill="{body}" opacity="0.14"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800" role="img" aria-label="房源示意插画">{"".join(parts)}</svg>'


def interior(index: int, palette: dict) -> str:
    wall = palette["wall"]
    wall2 = palette["wall2"]
    dark = palette["ink"]
    accent = palette["accent"]
    parts = [
        f'<defs><linearGradient id="wall{index}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{wall}"/><stop offset="1" stop-color="{wall2}"/>'
        f'</linearGradient>'
        f'<linearGradient id="view{index}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{palette["sky"][0]}"/><stop offset="1" stop-color="{palette["sky"][1]}"/>'
        f'</linearGradient></defs>',
        '<rect width="1200" height="800" fill="url(#wall%d)"/>' % index,
        f'<rect x="0" y="0" width="1200" height="64" fill="{dark}" opacity="0.08"/>',
        # 大窗
        f'<rect x="660" y="86" width="420" height="410" rx="6" fill="{dark}" opacity="0.9"/>',
        f'<rect x="676" y="102" width="388" height="378" rx="2" fill="url(#view{index})"/>',
        f'<circle cx="{900 + (index % 3) * 30}" cy="210" r="50" fill="{palette["glass"]}" opacity="0.82"/>',
    ]
    # 窗外楼群
    base_x = 676
    for i in range(5):
        h = 100 + ((i * 47 + index * 31) % 130)
        parts.append(
            f'<rect x="{base_x + 12 + i * 78}" y="{470 - h}" width="64" height="{h + 10}" '
            f'fill="{dark}" opacity="0.28"/>'
        )
    for i in range(4):
        parts.append(
            f'<rect x="{base_x + 12 + i * 84}" y="{470 - 20 - (i % 2) * 8}" width="62" height="26" '
            f'fill="{dark}" opacity="0.4"/>'
        )
    # 窗框
    parts.append(f'<rect x="858" y="102" width="12" height="378" fill="{dark}"/>')
    parts.append(f'<rect x="676" y="286" width="388" height="12" fill="{dark}"/>')
    parts.append(f'<rect x="640" y="490" width="460" height="18" rx="5" fill="{dark}" opacity="0.85"/>')
    # 地板与地毯
    parts.append(f'<rect x="0" y="600" width="1200" height="200" fill="{palette["soft"]}"/>')
    parts.append(f'<rect x="0" y="600" width="1200" height="16" fill="{dark}" opacity="0.2"/>')
    parts.append(f'<ellipse cx="430" cy="706" rx="310" ry="54" fill="{accent}" opacity="0.34"/>')
    parts.append(f'<ellipse cx="430" cy="706" rx="240" ry="38" fill="{wall}" opacity="0.5"/>')
    # 沙发
    parts.append(f'<rect x="120" y="484" width="410" height="138" rx="34" fill="{accent}" opacity="0.86"/>')
    parts.append(f'<rect x="100" y="520" width="60" height="104" rx="26" fill="{accent}"/>')
    parts.append(f'<rect x="490" y="520" width="60" height="104" rx="26" fill="{accent}"/>')
    parts.append(f'<rect x="140" y="432" width="370" height="74" rx="28" fill="{accent}" opacity="0.72"/>')
    parts.append(f'<rect x="188" y="454" width="124" height="82" rx="18" fill="{wall}" opacity="0.62"/>')
    parts.append(f'<rect x="336" y="454" width="124" height="82" rx="18" fill="{palette["soft"]}" opacity="0.72"/>')
    # 茶几
    parts.append(f'<rect x="310" y="632" width="300" height="20" rx="10" fill="{dark}" opacity="0.74"/>')
    parts.append(f'<rect x="338" y="652" width="16" height="56" fill="{dark}" opacity="0.62"/>')
    parts.append(f'<rect x="566" y="652" width="16" height="56" fill="{dark}" opacity="0.62"/>')
    parts.append(f'<rect x="390" y="606" width="60" height="26" rx="4" fill="{palette["green"]}" opacity="0.7"/>')
    # 落地灯
    parts.append(f'<rect x="620" y="240" width="8" height="390" fill="{dark}" opacity="0.72"/>')
    parts.append(
        f'<path d="M 576 240 L 672 240 L 650 176 L 598 176 Z" fill="{palette["glass"]}" opacity="0.92"/>'
    )
    parts.append(f'<ellipse cx="624" cy="632" rx="50" ry="14" fill="{dark}" opacity="0.7"/>')
    # 挂画
    parts.append(f'<rect x="230" y="130" width="200" height="150" rx="6" fill="{dark}" opacity="0.82"/>')
    parts.append(f'<rect x="244" y="144" width="172" height="122" fill="{wall}"/>')
    parts.append(f'<path d="M 244 240 L 310 176 L 368 230 L 416 196 L 416 266 L 244 266 Z" fill="{palette["green"]}" opacity="0.72"/>')
    parts.append(f'<circle cx="286" cy="182" r="17" fill="{palette["glass"]}"/>')
    # 绿植
    parts.append(f'<rect x="1008" y="548" width="110" height="128" rx="16" fill="{accent}" opacity="0.76"/>')
    for dx, dy, r in ((0, -60, 50), (-46, -18, 42), (44, -22, 44), (8, -112, 40)):
        parts.append(
            f'<ellipse cx="{1063 + dx}" cy="{548 + dy}" rx="{r}" ry="{r * 0.72}" '
            f'fill="{palette["green"]}" opacity="0.86"/>'
        )
    # 前景暗角
    parts.append(f'<rect x="0" y="760" width="1200" height="40" fill="{dark}" opacity="0.16"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800" role="img" aria-label="房源示意插画">{"".join(parts)}</svg>'


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for index in range(1, 13):
        palette = PALETTES[(index - 1) % len(PALETTES)]
        svg = exterior(index, palette) if index % 2 else interior(index, palette)
        target = OUT / f"property-{index:02d}.svg"
        target.write_text(svg + "\n", encoding="utf-8", newline="\n")
    print(f"wrote 12 SVGs -> {OUT}")


if __name__ == "__main__":
    main()
