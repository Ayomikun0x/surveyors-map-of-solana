#!/usr/bin/env python3
"""Build the static web page: current sheet, legend, parcel table, change log."""
import html
import json
import shutil
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def fmt(v):
    return f"${v/1e9:.2f}B" if v >= 1e9 else f"${v/1e6:.0f}M"


def main():
    snap = json.loads((ROOT / "data/latest.json").read_text())
    refs = {}
    if (ROOT / "data/grid-refs.json").exists():
        refs = json.loads((ROOT / "data/grid-refs.json").read_text())
    surveyed = datetime.fromisoformat(snap["surveyed_at_utc"]).strftime("%d %B %Y · %H:%M UTC")
    total = snap["totals"]["total_mapped_market_cap_usd"]

    rows = []
    for i, p in enumerate(snap["parcels_named"], 1):
        elev = f"{p['turnover']:.3f}" if p["surveyed"] else "unsurveyed"
        share = p["market_cap_usd"] / total * 100
        rows.append(
            f"<tr><td>{i}</td><td class='sym'>{html.escape(p['symbol'])}</td>"
            f"<td>{html.escape(p['name'])}</td><td>{refs.get(p['id'],'—')}</td>"
            f"<td class='num'>{fmt(p['market_cap_usd'])}</td>"
            f"<td class='num'>{share:.1f}%</td><td class='num'>{elev}</td></tr>")

    log_html = "<p>No re-survey yet. The change log appears after the second survey.</p>"
    if (ROOT / "output/change-log.json").exists():
        log = json.loads((ROOT / "output/change-log.json").read_text())
        items = "".join(f"<li>{html.escape(e['detail'])}</li>" for e in log["entries"]) \
            or "<li>No material changes between surveys.</li>"
        log_html = (f"<p>Re-survey {html.escape(log['from_utc'])} → {html.escape(log['to_utc'])}: "
                    f"total mapped estate {log['total_change_pct']:+.2f}%.</p><ul>{items}</ul>")

    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Surveyor's Map of Solana — Sheet {snap['sheet']}</title>
<style>
 body{{background:#f3ead3;color:#3e3024;font-family:Georgia,serif;margin:0;padding:2rem 1rem}}
 main{{max-width:1100px;margin:auto}}
 h1{{font-size:2.4rem;margin:.2rem 0}} .sub{{color:#78664e;font-style:italic}}
 img.sheet{{width:100%;border:2px solid #3e3024;margin:1.2rem 0}}
 table{{border-collapse:collapse;width:100%;font-family:ui-monospace,monospace;font-size:.92rem}}
 th,td{{border-bottom:1px solid #c9b98f;padding:.45rem .6rem;text-align:left}}
 td.num{{text-align:right}} td.sym{{font-weight:bold}}
 .note{{color:#78664e;font-size:.95rem;line-height:1.55}}
 footer{{margin-top:2rem;border-top:2px solid #3e3024;padding-top:1rem}}
</style></head><body><main>
<h1>Surveyor's Map of Solana</h1>
<p class="sub">A cadastral survey of the Solana ecosystem — parcels by market cap,
elevation by turnover. Sheet {snap['sheet']}, surveyed {surveyed}.
Total mapped estate {fmt(total)} across {snap['totals']['parcels_in_boundary']} parcels
({snap['totals']['parcels_named_on_sheet']} named,
{snap['totals']['unsurveyed_parcels']} unsurveyed).</p>
<img class="sheet" src="surveyors-map-solana-web.png" alt="Surveyor's Map of Solana map sheet">
<h2>How to read the sheet</h2>
<p class="note">Parcel <b>area</b> is proportional to market cap (USD) at survey time.
<b>Elevation</b> is turnover — 24h volume ÷ market cap — shown as hypsometric tint and
contour rings: green lowlands barely trade, brown peaks turn over a quarter of their
value a day. <b>Hatched</b> parcels returned no 24h volume; their elevation is unknown
and is never estimated. Grid references (A–H, 1–6) locate each parcel on the sheet.
Liquid-staking parcels subdivide staked SOL, so their area overlaps the SOL estate.</p>
<h2>Parcels on the sheet</h2>
<table><tr><th>#</th><th>Symbol</th><th>Name</th><th>Grid</th>
<th style="text-align:right">Market cap</th><th style="text-align:right">Share</th>
<th style="text-align:right">Elevation</th></tr>
{''.join(rows)}</table>
<h2>Re-survey change log</h2>
{log_html}
<footer>
<p class="note">Surveyed by Ajayi Samuel Tomiwa, B.Tech Surveying &amp; Geo-Informatics.
Boundary: CoinGecko 'solana-ecosystem' category, top 250 by market cap, excluding
fiat-pegged/tokenised instruments, wrapped/bridged representations and multichain
majors whose primary market is not Solana. Every exclusion is recorded in the
snapshot JSON. <b>Data by CoinGecko.</b> Not financial advice — a map, not a recommendation.</p>
</footer></main></body></html>"""

    web = ROOT / "web"
    web.mkdir(exist_ok=True)
    (web / "index.html").write_text(page)
    shutil.copy(ROOT / "output/surveyors-map-solana-web.png", web / "surveyors-map-solana-web.png")
    print(f"Web page built: {web}/index.html")


if __name__ == "__main__":
    main()
