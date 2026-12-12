#!/usr/bin/env python3
"""Render the Surveyor's Map of Solana sheet (A3 landscape, 300 dpi).

Reads data/latest.json, draws a cartographic map sheet:
  parcel area  ∝ market cap (USD)
  elevation    = turnover (24h volume / market cap), hypsometric tint + contours
  unsurveyed   = hatched (missing/zero volume; elevation never estimated)

Outputs output/surveyors-map-solana-A3.png and output/surveyors-map-solana-web.png
"""
import json
import math
import random
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FD = "/usr/share/fonts/truetype/dejavu/"
SERIF_B, SERIF = FD + "DejaVuSerif-Bold.ttf", FD + "DejaVuSerif.ttf"
SANS_B, SANS = FD + "DejaVuSans-Bold.ttf", FD + "DejaVuSans.ttf"
MONO = FD + "DejaVuSansMono.ttf"

W, H = 4961, 3508                      # A3 landscape @ 300 dpi
PARCH = (243, 234, 211)
INK = (62, 48, 36)
FAINT = (120, 102, 78)

# Hypsometric bands: (turnover ceiling, colour, label)
BANDS = [
    (0.005, (143, 174, 124), "Lowland        turnover < 0.005"),
    (0.02,  (181, 189, 127), "Plain            0.005 – 0.02"),
    (0.05,  (217, 194, 122), "Foothills       0.02 – 0.05"),
    (0.10,  (217, 160, 91),  "Hills              0.05 – 0.10"),
    (0.25,  (196, 123, 74),  "Highlands     0.10 – 0.25"),
    (9.99,  (156, 84, 58),   "Peaks            turnover > 0.25"),
]
UNSURVEYED = (196, 190, 178)
AGGREGATE = (205, 196, 172)


def band_colour(turnover):
    for ceil, col, _ in BANDS:
        if turnover < ceil:
            return col
    return BANDS[-1][1]


def fmt_usd(v):
    if v >= 1e9:
        return f"${v/1e9:.2f}B"
    if v >= 1e6:
        return f"${v/1e6:.0f}M"
    return f"${v:,.0f}"


# --- squarified treemap -----------------------------------------------------
def squarify(sizes, x, y, w, h):
    """Return list of (x, y, w, h) rects, area proportional to sizes."""
    total = sum(sizes)
    sizes = [s / total * w * h for s in sizes]
    rects = [None] * len(sizes)

    def worst(row, side):
        s = sum(row)
        return max(side * side * max(row) / (s * s), (s * s) / (side * side * min(row)))

    def layout(idxs, x, y, w, h):
        if not idxs:
            return
        if len(idxs) == 1:
            rects[idxs[0]] = (x, y, w, h)
            return
        side = min(w, h)
        row, i = [sizes[idxs[0]]], 1
        while i < len(idxs) and worst(row + [sizes[idxs[i]]], side) <= worst(row, side):
            row.append(sizes[idxs[i]])
            i += 1
        row_idx, rest = idxs[:i], idxs[i:]
        s = sum(row)
        if w >= h:  # vertical strip on the left
            strip_w = s / h
            cy = y
            for j, idx in enumerate(row_idx):
                rh = row[j] / strip_w
                rects[idx] = (x, cy, strip_w, rh)
                cy += rh
            layout(rest, x + strip_w, y, w - strip_w, h)
        else:       # horizontal strip on top
            strip_h = s / w
            cx = x
            for j, idx in enumerate(row_idx):
                rw = row[j] / strip_h
                rects[idx] = (cx, y, rw, strip_h)
                cx += rw
            layout(rest, x, y + strip_h, w, h - strip_h)

    layout(list(range(len(sizes))), x, y, w, h)
    return rects


def font(path, size):
    return ImageFont.truetype(path, int(size))


def centred(d, cx, y, text, fnt, fill=INK):
    tw = d.textlength(text, font=fnt)
    d.text((cx - tw / 2, y), text, font=fnt, fill=fill)
    return tw


def hatch(d, rect, colour=(110, 100, 86), gap=26, width=3):
    x, y, w, h = rect
    # diagonal lines clipped to rect
    for off in range(-int(h), int(w), gap):
        x1, y1 = x + off, y + h
        x2, y2 = x + off + h, y
        # clip segment to rect (simple param clip)
        pts = []
        for t in [i / 40 for i in range(41)]:
            px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            if x <= px <= x + w and y <= py <= y + h:
                pts.append((px, py))
        if len(pts) > 1:
            d.line([pts[0], pts[-1]], fill=colour, width=width)


def render(snapshot):
    img = Image.new("RGB", (W, H), PARCH)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(20261211)
    # parchment grain
    for _ in range(26000):
        px, py = rng.randrange(W), rng.randrange(H)
        a = rng.randrange(6, 20)
        d.point((px, py), fill=(160, 140, 105, a))

    # sheet border (double rule + corner ticks)
    d.rectangle([46, 46, W - 46, H - 46], outline=INK, width=6)
    d.rectangle([76, 76, W - 76, H - 76], outline=INK, width=2)
    for cx, cy in [(46, 46), (W - 46, 46), (46, H - 46), (W - 46, H - 46)]:
        d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], outline=INK, width=4)

    surveyed = datetime.fromisoformat(snapshot["surveyed_at_utc"])
    date_str = surveyed.strftime("%d %B %Y · %H:%M UTC")
    total = snapshot["totals"]["total_mapped_market_cap_usd"]

    # ---- header ----
    d.text((150, 120), "SURVEYOR'S MAP OF SOLANA", font=font(SERIF_B, 150), fill=INK)
    d.text((154, 300), "A cadastral survey of the Solana ecosystem — parcels by market cap, "
                       "elevation by turnover", font=font(SERIF, 52), fill=FAINT)
    hdr_r = [
        (f"SHEET {snapshot['sheet']}", SERIF_B, 64),
        (f"Surveyed {date_str}", SANS, 46),
        (f"Total mapped estate  {fmt_usd(total)}", SANS, 46),
        (f"{snapshot['totals']['parcels_in_boundary']} parcels in boundary · "
         f"{snapshot['totals']['parcels_named_on_sheet']} named", SANS, 46),
    ]
    hy = 128
    for text, fp, sz in hdr_r:
        f = font(fp, sz)
        d.text((W - 150 - d.textlength(text, font=f), hy), text, font=f, fill=INK)
        hy += sz + 26
    d.line([150, 440, W - 150, 440], fill=INK, width=3)

    # ---- map area ----
    MX, MY, MW, MH = 190, 560, 3340, 2380
    parcels = list(snapshot["parcels_named"])
    if snapshot.get("aggregate_remainder"):
        parcels.append(snapshot["aggregate_remainder"])
    rects = squarify([p["market_cap_usd"] for p in parcels], MX, MY, MW, MH)

    grid_cols, grid_rows = 8, 6
    # parcels
    for p, (x, y, w, h) in zip(parcels, rects):
        is_agg = p["id"] == "__remainder__"
        if is_agg:
            fill = AGGREGATE
        elif not p["surveyed"]:
            fill = UNSURVEYED
        else:
            fill = band_colour(p["turnover"])
        d.rectangle([x, y, x + w, y + h], fill=fill)
        # contours: inset rings, count rises with elevation
        if p["surveyed"] and not is_agg and min(w, h) > 90:
            rings = 1 + min(5, int(math.log10(max(p["turnover"], 1e-4) / 0.002 + 1) * 2.2))
            step = min(w, h) / (2 * (rings + 1))
            for r in range(1, rings + 1):
                inset = step * r
                if w - 2 * inset > 24 and h - 2 * inset > 24:
                    d.rounded_rectangle(
                        [x + inset, y + inset, x + w - inset, y + h - inset],
                        radius=max(1, min(60, inset, (w - 2 * inset) / 2 - 2, (h - 2 * inset) / 2 - 2)), outline=(96, 70, 44, 110), width=3)
        if not p["surveyed"] and not is_agg:
            hatch(d, (x, y, w, h))
        if is_agg:  # stipple
            for _ in range(int(w * h / 9000)):
                px, py = x + rng.random() * w, y + rng.random() * h
                d.ellipse([px, py, px + 5, py + 5], fill=(130, 116, 92, 160))
        d.rectangle([x, y, x + w, y + h], outline=(74, 56, 38), width=4)

    # labels
    for p, (x, y, w, h) in zip(parcels, rects):
        is_agg = p["id"] == "__remainder__"
        sym = p["symbol"] if not is_agg else "REMAINING PARCELS"
        cx, cy = x + w / 2, y + h / 2
        size = min(150, max(30, min(w, h) * 0.30))
        f = font(SERIF_B, size)
        while d.textlength(sym, font=f) > w - 36 and size > 26:
            size -= 6
            f = font(SERIF_B, size)
        if d.textlength(sym, font=f) > w - 20 or h < 64:
            continue
        lines = [(sym, f)]
        sub = font(SANS, max(28, size * 0.52))
        if h > size * 2.1:
            lines.append((fmt_usd(p["market_cap_usd"]), sub))
        if h > size * 3.0 and w > 240 and p["surveyed"] and not is_agg:
            lines.append((f"elev. {p['turnover']:.3f}", font(SANS, max(26, size * 0.44))))
        if not p["surveyed"] and h > size * 2.1:
            lines.append(("UNSURVEYED", font(SANS_B, max(26, size * 0.44))))
        th = sum(fnt.size * 1.18 for _, fnt in lines)
        ly = cy - th / 2
        for text, fnt in lines:
            centred(d, cx, ly, text, fnt, fill=(52, 40, 28))
            ly += fnt.size * 1.18
        # spot-height triangle on the highest ground
        if p["surveyed"] and not is_agg and p["turnover"] >= 0.25 and min(w, h) > 200:
            tx, ty = x + w - 92, y + 58
            d.polygon([(tx, ty - 34), (tx - 32, ty + 26), (tx + 32, ty + 26)],
                      outline=INK, width=4)
            centred(d, tx, ty + 36, f"{p['turnover']:.2f}", font(MONO, 40))

    # graticule + grid references
    for i in range(grid_cols + 1):
        gx = MX + MW * i / grid_cols
        d.line([gx, MY, gx, MY + MH], fill=(90, 74, 54, 70), width=2)
        if i < grid_cols:
            centred(d, gx + MW / grid_cols / 2, MY - 62, chr(65 + i), font(SERIF_B, 46), FAINT)
            centred(d, gx + MW / grid_cols / 2, MY + MH + 14, chr(65 + i), font(SERIF_B, 46), FAINT)
    for j in range(grid_rows + 1):
        gy = MY + MH * j / grid_rows
        d.line([MX, gy, MX + MW, gy], fill=(90, 74, 54, 70), width=2)
        if j < grid_rows:
            centred(d, MX - 52, gy + MH / grid_rows / 2 - 24, str(j + 1), font(SERIF_B, 46), FAINT)
            centred(d, MX + MW + 52, gy + MH / grid_rows / 2 - 24, str(j + 1), font(SERIF_B, 46), FAINT)
    d.rectangle([MX, MY, MX + MW, MY + MH], outline=INK, width=5)

    # grid reference per parcel (for the web table / change log)
    for p, (x, y, w, h) in zip(parcels, rects):
        col = min(grid_cols - 1, int((x + w / 2 - MX) / MW * grid_cols))
        row = min(grid_rows - 1, int((y + h / 2 - MY) / MH * grid_rows))
        p["grid_ref"] = f"{chr(65 + col)}{row + 1}"

    # ---- side panel: legend, scale, north point ----
    PX = MX + MW + 150
    PW = W - 150 - PX
    py = MY - 10
    d.text((PX, py), "LEGEND", font=font(SERIF_B, 72), fill=INK)
    py += 104
    d.text((PX, py), "Elevation = turnover", font=font(SANS_B, 44), fill=INK); py += 62
    d.text((PX, py), "(24h volume ÷ market cap)", font=font(SANS, 40), fill=FAINT); py += 72
    for _, col, label in BANDS:
        d.rectangle([PX, py, PX + 96, py + 58], fill=col, outline=INK, width=3)
        d.text((PX + 128, py + 4), label, font=font(MONO, 33), fill=INK)
        py += 74
    d.rectangle([PX, py, PX + 96, py + 58], fill=UNSURVEYED, outline=INK, width=3)
    hatch(d, (PX, py, 96, 58), gap=18, width=3)
    d.text((PX + 128, py + 4), "Unsurveyed (no volume)", font=font(MONO, 33), fill=INK)
    py += 74
    d.rectangle([PX, py, PX + 96, py + 58], fill=AGGREGATE, outline=INK, width=3)
    d.text((PX + 128, py + 4), "Remaining, aggregated", font=font(MONO, 33), fill=INK)
    py += 104

    d.text((PX, py), "AREA SCALE", font=font(SERIF_B, 60), fill=INK); py += 84
    px_per_usd = (MW * MH) / total
    sx = PX
    for val in (1e9, 1e8, 1e7):
        side = math.sqrt(val * px_per_usd)
        d.rectangle([sx, py + (400 - side), sx + side, py + 400],
                    outline=INK, width=4, fill=(255, 252, 240, 120))
        centred(d, sx + side / 2, py + 420, fmt_usd(val), font(MONO, 40))
        sx += side + 70
    py += 520
    d.text((PX, py), "Parcel area ∝ market cap.", font=font(SANS, 42), fill=FAINT); py += 58
    d.text((PX, py), "Squares drawn to true scale.", font=font(SANS, 42), fill=FAINT); py += 96

    # north point (compact, clear of the title block)
    nx, ny = PX + 90, py + 120
    d.polygon([(nx, ny - 105), (nx - 34, ny + 70), (nx, ny + 28), (nx + 34, ny + 70)], fill=INK)
    centred(d, nx, ny - 190, "N", font(SERIF_B, 72))
    d.text((PX + 190, py + 10), "Turnover north:", font=font(SANS_B, 44), fill=INK)
    d.text((PX + 190, py + 72), "ground rises with activity.", font=font(SANS, 40), fill=FAINT)
    py += 230

    # title block (drawing-office style)
    tb_y = MY + MH - 472
    d.rectangle([PX, tb_y, PX + PW, MY + MH], outline=INK, width=4)
    rows = [
        ("SURVEYED BY", "Ajayi Samuel Tomiwa"),
        ("QUALIFICATION", "B.Tech Surveying & Geo-Informatics"),
        ("DATUM", "CoinGecko Pro API (USD)"),
        ("SHEET", f"{snapshot['sheet']} · A3 · 1 of 1"),
    ]
    ry = tb_y
    for k, v in rows:
        d.text((PX + 34, ry + 22), k, font=font(SANS_B, 34), fill=FAINT)
        d.text((PX + 34, ry + 64), v, font=font(SERIF_B, 44), fill=INK)
        ry += 118
        if ry < MY + MH - 10:
            d.line([PX, ry, PX + PW, ry], fill=INK, width=2)

    # ---- footer notes ----
    fy = MY + MH + 96
    d.line([150, fy - 30, W - 150, fy - 30], fill=INK, width=3)
    notes = [
        "BOUNDARY — CoinGecko 'solana-ecosystem' category, top 250 by market cap, excluding fiat-pegged/tokenised",
        "instruments, wrapped/bridged representations and multichain majors whose primary market is not Solana.",
        "Liquid-staking parcels subdivide staked SOL; their area overlaps the SOL estate.  Hatched parcels returned no",
        "24h volume: elevation unknown and never estimated.  Re-surveyed daily; changes published as a change log.",
    ]
    for n in notes:
        d.text((150, fy), n, font=font(SANS, 40), fill=FAINT)
        fy += 56
    attr = "Data by CoinGecko"
    d.text((W - 150 - d.textlength(attr, font=font(SERIF_B, 56)), fy - 120),
           attr, font=font(SERIF_B, 56), fill=INK)
    sub = "Not financial advice. A map, not a recommendation."
    d.text((W - 150 - d.textlength(sub, font=font(SANS, 38)), fy - 52),
           sub, font=font(SANS, 38), fill=FAINT)
    return img, parcels


def main():
    snapshot = json.loads((ROOT / "data/latest.json").read_text())
    img, parcels = render(snapshot)
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    img.save(out / "surveyors-map-solana-A3.png", dpi=(300, 300))
    img.save(out / "surveyors-map-solana-A3.pdf", resolution=300.0)
    img.resize((2480, 1754), Image.LANCZOS).save(out / "surveyors-map-solana-web.png")
    # persist grid refs back into latest snapshot copy for web/changelog use
    refs = {p["id"]: p.get("grid_ref") for p in parcels}
    (ROOT / "data/grid-refs.json").write_text(json.dumps(refs, indent=2))
    print(f"Sheet rendered: {out}/surveyors-map-solana-A3.png ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
