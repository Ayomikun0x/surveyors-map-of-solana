# Surveyor's Map of Solana

**A cadastral survey of the Solana ecosystem — parcels by market cap, elevation by turnover.**

Built for the CoinGecko × Superteam Long Tail hackathon, Analytics / Data & Media track.

![The map sheet](output/screenshot-sheet.png)

Every token is a parcel of land on a proper cartographic map sheet. Parcel **area** is
proportional to market cap. **Elevation** is turnover — 24h volume ÷ market cap — drawn
as hypsometric tint and contour rings, from green lowlands that barely trade to brown
peaks that turn over a quarter of their value a day. The sheet carries the full furniture
of a survey plan: scale (area squares drawn to true scale), legend, north point
("turnover north"), grid references A–H / 1–6, title block, survey date, and the
surveyor's credit — because the surveyor is one: Ajayi Samuel Tomiwa,
B.Tech Surveying & Geo-Informatics.

## What the first survey found (11 December 2026, 09:38 UTC)

- **126 parcels** inside the boundary, **$44.83B** of mapped estate, 40 named on the sheet.
- **SOL is one enormous estate**: $33.88B, **75.6%** of everything mapped. The next
  largest parcel, PUMP ($821M), would fit inside it 41 times.
- **The peaks are small and restless**: FIGHT (elevation 0.603 — 60% of its value trades
  daily), JTO (0.306), PENGU (0.275), TRUMP (0.243), WIF (0.238).
- **The lowlands are staked SOL**: liquid-staking parcels (BNSOL, JUPSOL, MSOL, INF…)
  sit at elevation < 0.005, subdividing the main estate.
- **2 parcels are unsurveyed** (DSOL, DFDVSOL): they returned no 24h volume, so they are
  hatched on the sheet. A surveyor does not guess elevation.
- 86 smaller parcels ($2.50B combined) are aggregated into one labelled parcel.

## The daily re-survey

The ecosystem is re-surveyed daily. Each survey freezes a dated snapshot JSON; diffing
two snapshots publishes a change log — parcels that grew or shrank, elevation changes,
rank overtakes, parcels entering/leaving the named sheet, and parcels that became
unsurveyed.

**Second survey (12 December 2026, 09:39 UTC)** — a real 24-hour interval:
128 parcels, **$45.33B** mapped (**+1.11%** on the day), 40 named and 88 aggregated
($2.53B), SOL $34.27B / 75.6% with elevation up 0.072 → 0.094, and the same
2 unsurveyed parcels (DSOL, DFDVSOL). The change log in `output/change-log.md`
(47 entries) records GRASS as the biggest named gainer (+8.0%, $224M → $242M,
overtaking TRUMP), OZA +6.0%, TRUMP and USELESS +5.3% each, JTO's elevation
collapsing 0.306 → 0.115, SKR entering the named sheet at #40 while FIGHT —
the previous day's highest peak — left it, and seven rank overtakes in all.
The first survey's two-minute proof diff (estate +0.11%; GRASS overtook SPX)
is superseded by this daily log.

**Third survey (13 December 2026, 09:38 UTC)** — another 24-hour interval:
128 parcels, **$45.68B** mapped (**+0.77%** on the day), 40 named and 88 aggregated
($2.55B), SOL $34.48B / 75.5% with elevation down 0.094 → 0.049, and the same
2 unsurveyed parcels (DSOL, DFDVSOL). The change log in `output/change-log.md`
(47 entries) records JUP as the biggest named gainer (+6.8%, $642M → $685M),
PUMP +5.8% ($809M → $856M), GRASS the biggest named shrinker (-3.4%,
$242M → $234M) as TRUMP overtook it back, FIGHT re-entering the named sheet at
#37 while SKR left it, JLP overtaking JITOSOL, and five rank overtakes in all.

**Fourth and final pre-submission survey (14 December 2026, 09:39 UTC)** —
125 parcels, **$45.04B** mapped (**-1.40%** on the day; +0.47% across the
four-day record from $44.83B on 11 Dec), 40 named and 85 aggregated
($2.49B), SOL $34.00B / 75.5% with elevation 0.050, and the same
2 unsurveyed parcels (DSOL, DFDVSOL). The change log in `output/change-log.md`
(52 entries) records TRUMP as the biggest named gainer (+4.8%, $243M → $255M,
elevation 0.197 → 0.254), FIGHT and NPC +3.3% each, BP as the biggest named
shrinker (-11.6%, $154M → $136M) as SOON and GEOD overtook it, PENGU's
elevation jumping 0.184 → 0.412 (the day's highest peak), and eight rank
overtakes in all. No parcel entered or left the named sheet.

If the returns are too incomplete to publish honestly (>20% of parcels missing market
cap), the survey **refuses**: no sheet is drawn, and the refusal is logged. Missing
volume never blocks publication — the parcel is hatched "unsurveyed" instead.

## How CoinGecko API is used

One endpoint, used as the survey datum:

```
GET https://pro-api.coingecko.com/api/v3/coins/markets
    ?vs_currency=usd&category=solana-ecosystem&order=market_cap_desc
    &per_page=250&page=1&price_change_percentage=24h
```

Market cap gives parcel area; 24h total volume gives elevation (turnover);
24h price change is recorded in the snapshot. Every number on the sheet is a computed
statistic from the frozen snapshot — nothing is hand-entered. **Data by CoinGecko**
attribution is printed on the sheet, the web page and the change log.

## How Solana is used

The survey boundary is the Solana ecosystem itself: CoinGecko's `solana-ecosystem`
category, with an explicit cadastral boundary applied on top (below). The map's subject,
parcels and daily re-survey are all Solana-native tokens — SOL, its liquid-staking
subdivisions, and the ecosystem's protocols and memecoins.

## Methodology & honesty notes

- **Boundary.** CoinGecko's category includes assets whose headline market cap is not
  Solana's: global stablecoins (USDT, USDC), tokenised treasuries/equities, wrapped or
  bridged representations (WBTC, cbBTC), and multichain majors whose primary market is
  elsewhere (LINK, AAVE). A cadastral survey does not map land outside its boundary, so
  these are excluded by explicit, published rules in `src/survey.py`. **Every exclusion
  (124 in the first survey) is recorded with its reason in the snapshot JSON.**
- **Area** ∝ market cap (USD) at survey time. **Elevation** = 24h volume ÷ market cap.
  Contour rings and tint bands are deterministic functions of elevation.
- **Unsurveyed rule.** Missing/zero volume ⇒ hatched parcel, elevation unknown, never
  estimated. Missing market cap on >20% of parcels ⇒ the survey refuses to publish.
- **Overlap.** Liquid-staking parcels (JITOSOL, MSOL, …) subdivide staked SOL; their
  area overlaps the SOL estate and is not additive supply. Noted on the sheet.
- **Aggregation.** Parcels beyond the top 40 are aggregated into one labelled parcel;
  its elevation is the volume-weighted turnover of its members.
- **Snapshot dating.** Each snapshot JSON records the exact UTC survey time, endpoint,
  parameters, boundary definition, exclusions and totals. The sheet prints its survey
  date and time. Market data moves; the sheet is a dated record, not a live quote.
- Not financial advice. A map, not a recommendation.

## Run it

```bash
pip install pillow
cp .env.example .env        # add your CoinGecko Pro API key
export COINGECKO_API_KEY=...   # or set it in your shell

python3 src/survey.py        # fetch + validate + freeze data/snapshot-*.json
python3 src/render_map.py    # draw output/surveyors-map-solana-A3.png (+ PDF, web size)
python3 src/changelog.py data/snapshot-OLD.json data/snapshot-NEW.json
python3 src/build_web.py     # build web/index.html
```

The A3 sheet is 4961×3508 px (300 dpi) with a print-ready PDF alongside it.
`src/flyover.py` renders the 60-second flyover video from the sheet and the
voiceover lines in `output/vo/` (regenerate narration with any TTS; lines are in
`docs/submission.md`).

## Layout

```
src/survey.py       fetch → boundary → validate/refuse → frozen snapshot JSON
src/render_map.py   cartographic sheet renderer (treemap parcels, contours, furniture)
src/changelog.py    diff two snapshots → published change log
src/build_web.py    static page: sheet, legend, parcel table, change log
src/flyover.py      60s flyover video (pan/zoom + voiceover + subtitles)
data/               frozen survey snapshots (the record)
output/             A3 poster PNG/PDF, web sheet, change log, screenshots, flyover
web/                static web page
docs/submission.md  demo script + paste-ready submission fields
```
