# Submission pack — Surveyor's Map of Solana

Track: **Analytics / Data & Media** (CoinGecko × Superteam Long Tail)  
Deadline: 15 Dec 2026 23:59 UTC

## Links

- GitHub repo: https://github.com/Ayomikun0x/surveyors-map-of-solana
- X post (tag @coingecko_api and @superteam): https://x.com/ajayiayotomiwaa/status/2131464931463872519 (posted 11 Dec 2026)
- Demo video (≤3 min, public link): https://x.com/ajayiayotomiwaa/status/2131464931463872519 (own-voice demo attached to post 6 of the thread; local file `output/demo-own-voice.mp4`, 2:58)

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
survey refuses to publish at all. First survey (11 Dec 2026, 09:38 UTC): 126 parcels,
$44.83B mapped, 40 named and 86 aggregated, SOL alone 75.6% of the estate, peaks at
FIGHT/JTO/PENGU, and 2 unsurveyed parcels. Second survey, exactly a day later
(12 Dec 2026, 09:39 UTC): 128 parcels, $45.33B mapped (+1.11% on the day), 40 named
and 88 aggregated, SOL $34.27B / 75.6% with elevation up 0.072 → 0.094, and the same
2 unsurveyed parcels (DSOL, DFDVSOL). The real 24-hour change log (47 entries)
records GRASS as the biggest named gainer (+8.0%, $224M → $242M, overtaking TRUMP),
OZA +6.0%, TRUMP and USELESS +5.3% each, JTO's elevation collapsing 0.306 → 0.115,
SKR entering the named sheet at #40 and FIGHT — yesterday's highest peak — leaving
it, plus seven rank overtakes in all.
Third survey (13 Dec 2026, 09:38 UTC): 128 parcels, $45.68B mapped
(+0.77% on the day), 40 named and 88 aggregated, SOL $34.48B / 75.5% with
elevation down 0.094 → 0.049, and the same 2 unsurveyed parcels (DSOL, DFDVSOL).
The change log (47 entries) records JUP as the biggest named gainer (+6.8%,
$642M → $685M), PUMP +5.8%, GRASS -3.4% as TRUMP overtook it back, FIGHT
re-entering the named sheet at #37 while SKR left it, JLP overtaking JITOSOL,
and five rank overtakes in all.
Fourth and final pre-submission survey (14 Dec 2026, 09:39 UTC): 125 parcels,
$45.04B mapped (-1.40% on the day; +0.47% across the four-day record from
$44.83B on 11 Dec), 40 named and 85 aggregated, SOL $34.00B / 75.5% with
elevation 0.050, and the same 2 unsurveyed parcels (DSOL, DFDVSOL).
The change log (52 entries) records TRUMP as the biggest named gainer (+4.8%,
$243M → $255M), FIGHT and NPC +3.3% each, BP as the biggest named shrinker
(-11.6%, $154M → $136M) as SOON and GEOD overtook it, PENGU's elevation
jumping 0.184 → 0.412 (the day's highest peak), and eight rank overtakes
in all. No parcel entered or left the named sheet.

**How CoinGecko API is used:** CoinGecko Pro API `GET /coins/markets` with
`category=solana-ecosystem` is the survey datum: market cap sets parcel area, 24h
volume sets elevation, and the category defines the starting boundary. Every figure on
the sheet is computed from the frozen snapshot; "Data by CoinGecko" is printed on the
sheet, web page and change log.

**How Solana is used:** The survey boundary is the Solana ecosystem — SOL, its
liquid-staking subdivisions and Solana-native protocol/memecoin parcels — re-surveyed
daily as the ecosystem changes.

**Team / X handle:** @ajayiayotomiwaa

## Demo video

Final local cut: `output/demo.mp4` — 2:33, 1920×1080, H.264 + AAC, Ronan
voiceover, burned-in subtitles.

1. **0:00–0:09 Hook.** Flyover opening: Solana surveyed like land; surveyor's
   credentials and parcel concept.
2. **0:09–0:23 Read the sheet.** Parcels/legend pan: area, elevation, scale,
   grid references, north point and title block.
3. **0:23–0:37 First survey.** Frozen-record card: 126 parcels, $44.83B,
   40 named, 86 aggregated, 2 unsurveyed.
4. **0:37–0:51 SOL estate.** Map zoom: SOL $33.88B / 75.6%; PUMP next at $821M.
5. **0:51–1:05 Peaks.** Peaks screenshot and evidence card: FIGHT 60.3%,
   JTO 30.6%, PENGU 27.5% daily turnover; activity is not safety.
6. **1:05–1:17 Lowlands.** Map pan: BNSOL/JUPSOL near 0.3% turnover and the
   liquid-staking overlap warning.
7. **1:17–1:31 Honest gaps.** Hatched DSOL/DFDVSOL; no guessed elevation;
   refusal rule if >20% of parcels lack market cap.
8. **1:31–1:46 Boundary.** Boundary card: 124 exclusions, each recorded with
   its reason.
9. **1:46–2:00 CoinGecko datum.** Endpoint and field mapping; dated frozen
   snapshot and attribution.
10. **2:00–2:15 Daily re-survey.** Change-log card: two-minute proof run,
    estate +0.11%, GRASS overtook SPX.
11. **2:15–2:25 Outputs.** A3 poster and web sheet with parcel table/grid refs.
12. **2:25–2:33 Close.** Flyover pull-back: "Print it, pin it, and re-survey
    tomorrow… Data by CoinGecko."

## X thread

Ready to post from `docs/x-thread.md` (6 posts, attachments specified per post).
Post it, then paste the first post's URL into the X link placeholder above.
