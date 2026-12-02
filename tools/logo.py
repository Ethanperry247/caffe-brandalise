"""Build the Caffè Brandalise logo files (mark E2 + Fraunces wordmark, outlined).

Usage:
    uv run --with fonttools --with uharfbuzz python tools/logo.py path/to/Fraunces[SOFT,WONK,opsz,wght].ttf

Fraunces is OFL, from github.com/google/fonts (ofl/fraunces). The wordmark is converted
to outlines, so the SVGs don't need the font installed. PNG/ICO exports are done
separately by tools/export_icons.sh (headless Chrome + Pillow).
"""
import math
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "brand" / "logo"

PINE, NIGHT, CLAY, INK, SNOW, MIST = "#1F3A2E", "#14261D", "#C9743F", "#1E2A24", "#F4F1EA", "#EEF0EA"

# Mark E2: bean outline + tapered S-ridge crease (cut out), tilted -16 deg about (50,50).
BEAN = "M9 53 C8 33 30 20 54 21 C77 22 93 34 92 50 C91 69 71 80 48 79 C25 78 10 70 9 53Z"
CREASE = "M8 58 C24 61 36 57 47 30 L57 45 C66 38 80 38 93 45 C80 43 68 45 58 57 L47 44 C39 63 25 67 8 58Z"
TILT = -16


def bean_bbox():
    """Tight bbox of the tilted bean, by sampling its cubic segments."""
    pts = [(9, 53), (8, 33), (30, 20), (54, 21), (77, 22), (93, 34), (92, 50), (91, 69), (71, 80),
           (48, 79), (25, 78), (10, 70), (9, 53)]
    a = math.radians(TILT)
    xs, ys = [], []
    for i in range(0, 12, 3):
        p0, p1, p2, p3 = pts[i:i + 4]
        for k in range(101):
            t = k / 100
            x = (1-t)**3*p0[0] + 3*(1-t)**2*t*p1[0] + 3*(1-t)*t**2*p2[0] + t**3*p3[0]
            y = (1-t)**3*p0[1] + 3*(1-t)**2*t*p1[1] + 3*(1-t)*t**2*p2[1] + t**3*p3[1]
            dx, dy = x - 50, y - 50
            xs.append(50 + dx*math.cos(a) - dy*math.sin(a))
            ys.append(50 + dx*math.sin(a) + dy*math.cos(a))
    return min(xs), min(ys), max(xs), max(ys)


def mark_group(color, uid="m"):
    """The mark as SVG elements in the 0-100 box: bean in `color`, crease transparent."""
    return (f'<defs><mask id="{uid}" maskUnits="userSpaceOnUse" x="0" y="0" width="100" height="100">'
            f'<path d="{BEAN}" fill="#fff"/><path d="{CREASE}" fill="#000"/></mask></defs>'
            f'<g transform="rotate({TILT} 50 50)"><path d="{BEAN}" fill="{color}" mask="url(#{uid})"/></g>')


def svg(w, h, vb, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}" height="{h:g}" viewBox="{vb}" '
            f'role="img" aria-label="{title}"><title>{title}</title>{body}</svg>\n')


def wordmark(font_path, text="Caffè Brandalise", opsz=48):
    """Shape with HarfBuzz (kerning, the ff ligature) and outline with fontTools.
    Returns (svg path d, width, ascent-to-baseline box) in font units, y up flipped to y down."""
    blob = hb.Blob.from_file_path(str(font_path))
    face = hb.Face(blob)
    hfont = hb.Font(face)
    loc = {"wght": 400, "opsz": opsz}
    tt = TTFont(str(font_path))
    for ax in tt["fvar"].axes:
        loc.setdefault(ax.axisTag, ax.defaultValue)
    hfont.set_variations(loc)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hfont, buf, {"kern": True, "liga": True})
    gs = tt.getGlyphSet(location=loc)
    order = tt.getGlyphOrder()
    pen = SVGPathPen(gs)
    bounds = BoundsPen(gs)
    x = 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = order[info.codepoint]
        t = (1, 0, 0, -1, x + pos.x_offset, -pos.y_offset)  # flip y: font y-up -> svg y-down
        gs[name].draw(TransformPen(pen, t))
        gs[name].draw(TransformPen(bounds, t))
        x += pos.x_advance
    return pen.getCommands(), bounds.bounds, tt["head"].unitsPerEm


def main(font_path):
    OUT.mkdir(parents=True, exist_ok=True)
    x0, y0, x1, y1 = bean_bbox()
    pad = 1.5
    vb = f"{x0-pad:.2f} {y0-pad:.2f} {x1-x0+2*pad:.2f} {y1-y0+2*pad:.2f}"
    mw, mh = x1 - x0 + 2*pad, y1 - y0 + 2*pad

    # Marks
    for name, color in [("mark-pine", PINE), ("mark-clay", CLAY), ("mark-snow", SNOW), ("mark-ink", INK)]:
        (OUT / f"{name}.svg").write_text(svg(mw*4, mh*4, vb, mark_group(color), "Caffè Brandalise"))

    # Favicon: pine on light tabs, clay on dark tabs. Square box so browsers don't squash it.
    side = max(mw, mh)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    fvb = f"{cx-side/2:.2f} {cy-side/2:.2f} {side:.2f} {side:.2f}"
    fav = (f'<style>path{{fill:{PINE}}}@media (prefers-color-scheme:dark){{path{{fill:{CLAY}}}}}</style>'
           + mark_group("currentColor").replace(f'fill="currentColor"', ""))
    # the mask's own paths need their fills kept: re-add them explicitly
    fav = fav.replace(f'<path d="{BEAN}" fill="#fff"/>', f'<path d="{BEAN}" style="fill:#fff"/>')
    fav = fav.replace(f'<path d="{CREASE}" fill="#000"/>', f'<path d="{CREASE}" style="fill:#000"/>')
    (ROOT / "favicon.svg").write_text(svg(32, 32, fvb, fav, "Caffè Brandalise"))

    # App icon source: mark centred on a mist square (iOS/Android add their own rounding).
    s = side * 1.5
    avb = f"{cx-s/2:.2f} {cy-s/2:.2f} {s:.2f} {s:.2f}"
    app = f'<rect x="{cx-s/2:.2f}" y="{cy-s/2:.2f}" width="{s:.2f}" height="{s:.2f}" fill="{MIST}"/>' + mark_group(PINE)
    (OUT / "app-icon.svg").write_text(svg(512, 512, avb, app, "Caffè Brandalise"))

    # Lockups: mark + outlined wordmark, cap height tuned to the mark.
    d, (bx0, by0, bx1, by1), upm = wordmark(font_path)
    text_h = mh * 0.62                      # wordmark x-to-cap block relative to the mark
    k = text_h / (by1 - by0)
    gap = mw * 0.16
    tx = x1 + pad + gap - bx0 * k
    ty = cy - (by0 + by1) / 2 * k
    total_w = (x1 + pad + gap + (bx1 - bx0) * k) - (x0 - pad) + pad
    lvb = f"{x0-pad:.2f} {y0-pad:.2f} {total_w:.2f} {mh:.2f}"
    for name, mcol, tcol in [("lockup-light-bg", PINE, INK), ("lockup-dark-bg", CLAY, SNOW)]:
        body = mark_group(mcol) + f'<path transform="translate({tx:.3f} {ty:.3f}) scale({k:.6f})" d="{d}" fill="{tcol}"/>'
        (OUT / f"{name}.svg").write_text(svg(total_w*4, mh*4, lvb, body, "Caffè Brandalise"))
    # Wordmark alone
    wvb = f"{bx0:.1f} {by0:.1f} {bx1-bx0:.1f} {by1-by0:.1f}"
    for name, col in [("wordmark-ink", INK), ("wordmark-snow", SNOW)]:
        (OUT / f"{name}.svg").write_text(svg((bx1-bx0)/upm*64, (by1-by0)/upm*64, wvb,
                                             f'<path d="{d}" fill="{col}"/>', "Caffè Brandalise"))
    print("wrote", sorted(p.name for p in OUT.glob("*.svg")), "+ favicon.svg")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
