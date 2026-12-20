#!/usr/bin/env python3
"""Crop the demo screenshots and add vector outlines for print legibility.

Reads the untouched screenshots in report/figures/ and writes cropped,
annotated PDFs beside them. Requires Pillow and rsvg-convert.
"""

from __future__ import annotations

import base64
import io
import subprocess
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageFont

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent

QUESTION = "#5AA9FF"
ANSWER = "#4CC38A"
CITATION = "#FFC857"
TEXT = "#333333"

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
LEGEND_FONT = 16


def rect(x0: float, y0: float, x1: float, y1: float, color: str, width: float = 3, rx: float = 8, extra: str = "") -> str:
    return (
        f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" '
        f'rx="{rx}" fill="none" stroke="{color}" stroke-width="{width}" {extra}/>'
    )


def filled_rect(x0: float, y0: float, x1: float, y1: float, color: str, opacity: float, rx: float = 6) -> str:
    return (
        f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" '
        f'rx="{rx}" fill="{color}" fill-opacity="{opacity}"/>'
    )


def offset_box(box, origin):
    x0, y0, x1, y1 = box
    ox, oy = origin
    return x0 - ox, y0 - oy, x1 - ox, y1 - oy


def legend_svg(items, width: int, y: int, height: int = 38) -> str:
    """Lay out colored outline swatches with labels centered in a white strip."""
    font = ImageFont.truetype(FONT_PATH, LEGEND_FONT)
    swatch_w = 24
    gap_swatch_text = 8
    gap_items = 28
    item_widths = [swatch_w + gap_swatch_text + font.getlength(label) for _, label in items]
    total = sum(item_widths) + gap_items * (len(items) - 1)
    x = (width - total) / 2
    baseline = y + height / 2 + LEGEND_FONT * 0.35
    parts = []
    for (color, label), item_width in zip(items, item_widths, strict=True):
        parts.append(
            f'<rect x="{x:.1f}" y="{baseline - 13:.1f}" width="{swatch_w}" height="14" rx="4" '
            f'fill="none" stroke="{color}" stroke-width="3"/>'
        )
        parts.append(
            f'<text x="{x + swatch_w + gap_swatch_text:.1f}" y="{baseline:.1f}" '
            f'font-family="DejaVu Sans" font-size="{LEGEND_FONT}" fill="{TEXT}">{escape(label)}</text>'
        )
        x += item_width + gap_items
    return "".join(parts)


def make_figure(
    source: str,
    output: str,
    crop: tuple[int, int, int, int],
    boxes: list[tuple],
    legend: list[tuple[str, str]],
    legend_note: str | None = None,
) -> None:
    im = Image.open(FIGURES / source).convert("RGB")
    left, top, right, bottom = crop
    cropped = im.crop(crop)
    width, height = cropped.size

    buf = io.BytesIO()
    cropped.save(buf, format="PNG", optimize=True)
    encoded = base64.b64encode(buf.getvalue()).decode("ascii")

    body = []
    # Box coordinates are expressed in original screenshot pixels.
    for kind, coords in boxes:
        x0, y0, x1, y1 = offset_box(coords, (left, top))
        if kind == "question":
            body.append(rect(x0, y0, x1, y1, QUESTION, width=3, rx=14))
        elif kind == "answer":
            body.append(rect(x0, y0, x1, y1, ANSWER, width=3, rx=8))
        elif kind == "card":
            body.append(rect(x0, y0, x1, y1, CITATION, width=3, rx=10))
        elif kind == "citation":
            body.append(filled_rect(x0, y0, x1, y1, CITATION, 0.14, rx=5))
            body.append(rect(x0, y0, x1, y1, CITATION, width=2.2, rx=5))
        elif kind == "selection":
            body.append(rect(x0, y0, x1, y1, CITATION, width=3, rx=8))

    legend_height = 40
    total_height = height + legend_height
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{total_height}" '
        f'viewBox="0 0 {width} {total_height}">',
        f'<rect x="0" y="0" width="{width}" height="{total_height}" fill="#FFFFFF"/>',
        f'<defs><clipPath id="image-clip"><rect x="0" y="0" width="{width}" height="{height}"/></clipPath></defs>',
        f'<image x="0" y="0" width="{width}" height="{height}" '
        f'href="data:image/png;base64,{encoded}"/>',
        '<g clip-path="url(#image-clip)">',
        *body,
        '</g>',
    ]
    if legend_note is not None:
        svg.append(
            f'<text x="{width / 2:.1f}" y="{height + 25:.1f}" text-anchor="middle" '
            f'font-family="DejaVu Sans" font-size="{LEGEND_FONT}" fill="{TEXT}">{escape(legend_note)}</text>'
        )
    else:
        svg.append(legend_svg(legend, width, height))
    svg.append("</svg>")

    with tempfile.TemporaryDirectory(prefix="kanggraph-fig-") as tmp:
        svg_path = Path(tmp) / "figure.svg"
        svg_path.write_text("\n".join(svg), encoding="utf-8")
        subprocess.run(
            ["rsvg-convert", "-f", "pdf", "-o", str(FIGURES / output), str(svg_path)],
            check=True,
        )
    print(f"{output}: crop={width}x{height}, pdf height={total_height}")


def main() -> None:
    make_figure(
        "demo-document-selection.png",
        "demo-document-selection-cropped.pdf",
        (330, 492, 1160, 790),
        [
            ("selection", (351, 529, 463, 572)),
            ("selection", (343, 642, 1147, 721)),
            ("selection", (343, 727, 1147, 796)),
        ],
        [],
        legend_note="Amber outlines mark the selected KG strategy and ready PDFs.",
    )

    make_figure(
        "demo-cross-page.png",
        "demo-cross-page-cropped.pdf",
        (395, 72, 1265, 602),
        [
            ("question", (770, 80, 1256, 185)),
            ("card", (405, 246, 621, 327)),
            ("card", (625, 246, 847, 327)),
            ("answer", (400, 335, 1215, 596)),
            ("citation", (581, 385, 733, 406)),
            ("citation", (886, 443, 1044, 464)),
            ("citation", (745, 570, 903, 591)),
        ],
        [(QUESTION, "Question"), (ANSWER, "Answer"), (CITATION, "Citations")],
    )

    make_figure(
        "demo-cross-document-text.png",
        "demo-cross-document-text-cropped.pdf",
        (395, 72, 1265, 482),
        [
            ("question", (770, 80, 1256, 163)),
            ("card", (405, 228, 625, 305)),
            ("card", (630, 228, 939, 305)),
            ("answer", (400, 315, 1214, 469)),
            ("citation", (620, 364, 778, 385)),
            ("citation", (506, 445, 649, 466)),
        ],
        [(QUESTION, "Question"), (ANSWER, "Answer"), (CITATION, "Citations")],
    )

    make_figure(
        "demo-cross-document-chart.png",
        "demo-cross-document-chart-cropped.pdf",
        (395, 72, 1265, 412),
        [
            ("question", (770, 80, 1256, 163)),
            ("card", (405, 228, 689, 305)),
            ("card", (694, 228, 925, 305)),
            ("answer", (400, 315, 1194, 400)),
            ("citation", (510, 340, 671, 361)),
            ("citation", (932, 375, 1068, 396)),
        ],
        [(QUESTION, "Question"), (ANSWER, "Answer"), (CITATION, "Citations")],
    )


if __name__ == "__main__":
    main()
