# Submission pack — Surveyor's Map of Solana

Track: **Analytics / Data & Media** (CoinGecko × Superteam Long Tail)
Deadline: 15 Dec 2026 23:59 UTC

Links to fill in before submitting:
- GitHub repo: ____
- X post (tag @coingecko_api and @superteam): ____
- Demo video (≤3 min, public link): ____

## Paste-ready fields

**Project name:** Surveyor's Map of Solana

**One-liner:** A B.Tech surveyor maps the Solana ecosystem like land — parcels by
market cap, elevation by turnover, re-surveyed daily with a published change log.

**Description:**
Every Solana token is a parcel on a proper cartographic map sheet. Parcel area is
proportional to market cap; elevation is turnover (24h volume ÷ market cap), drawn as
hypsometric tint and contour rings from green lowlands to brown peaks. The sheet has a
true area scale, legend, north point, grid references and a title block, and prints as
an A3 poster. The ecosystem is re-surveyed daily: each survey freezes a dated snapshot,
and diffing snapshots publishes a change log — parcels that grew, shrank, overtook
neighbours, or became unsurveyed. Parcels that return no volume are hatched
"unsurveyed" — elevation is never estimated — and if returns are too incomplete, the
survey refuses to publish at all. First survey (11 Dec 2026): 126 parcels, $44.83B
mapped, SOL alone 75.6% of the estate, peaks at FIGHT/JTO/PENGU, 2 unsurveyed parcels.

**How CoinGecko API is used:** CoinGecko Pro API `GET /coins/markets` with
`category=solana-ecosystem` is the survey datum: market cap sets parcel area, 24h
volume sets elevation. Every figure on the sheet is computed from the frozen snapshot;
"Data by CoinGecko" is printed on the sheet, web page and change log.

**How Solana is used:** The survey boundary is the Solana ecosystem — SOL, its
liquid-staking subdivisions and Solana-native protocol/memecoin parcels — re-surveyed
daily as the ecosystem changes.

## Demo video script (≤3 min)

1. **0:00–0:20 Hook.** Full sheet on screen. "This is Solana, surveyed like land.
   I'm a surveyor — B.Tech Surveying & Geo-Informatics — so I mapped the ecosystem
   the way we map terrain."
2. **0:20–0:50 Read the sheet.** Zoom to SOL estate, then the subdivided east.
   "Area is market cap. SOL is 75.6% of everything. Elevation is turnover: green
   lowlands barely trade, brown peaks turn over a quarter of their value a day."
3. **0:50–1:20 Peaks and lowlands.** Pan FIGHT/JTO/PENGU, then BNSOL/JITOSOL.
   "The peaks are small and restless. The lowlands are staked SOL, elevation near zero."
4. **1:20–1:45 Honesty.** Zoom to hatched DSOL. "Two parcels returned no volume.
   A surveyor does not guess — they're hatched unsurveyed. If returns are too
   incomplete, the survey refuses to publish."
5. **1:45–2:15 Boundary.** Show snapshot JSON exclusions. "CoinGecko's category
   includes global stablecoins and wrapped BTC whose market cap isn't Solana's.
   The boundary excludes them by published rules — all 124 exclusions are recorded."
6. **2:15–2:45 Re-survey.** Run survey + changelog live. "Re-surveyed daily; the
   change log publishes what grew, shrank and overtook. Even two minutes apart,
   GRASS overtook SPX."
7. **2:45–3:00 Close.** Full sheet + A3 poster. "Print it, pin it, re-survey
   tomorrow. Surveyor's Map of Solana. Data by CoinGecko."

The 60-second flyover (`output/flyover.mp4`) can serve as the X post video or be
extended with the live re-survey segment for the full demo.

## Flyover narration (as recorded)

1. This is Solana, surveyed like land. One hundred and twenty-six parcels,
   forty-four point eight billion dollars of mapped estate.
2. One estate dominates the sheet. SOL holds thirty-three point nine billion —
   three quarters of everything inside the boundary.
3. Area is market cap. Elevation is turnover: how much of a parcel trades in a
   day. Green is lowland. Brown is high ground.
4. The peaks are small and restless. FIGHT turns over sixty percent of its
   value daily. Jito and Pengu stand above a quarter.
5. The lowlands barely move. Staked-SOL parcels subdivide the main estate —
   quiet ground, elevation near zero.
6. Two parcels returned no volume at all. A surveyor does not guess. They are
   hatched, and marked unsurveyed.
7. Eighty-seven smaller parcels share the remaining ground, aggregated and
   labelled as such.
8. Re-surveyed daily, every change is published. Already, Grass has overtaken
   SPX. This is the Surveyor's Map of Solana. Data by CoinGecko.
