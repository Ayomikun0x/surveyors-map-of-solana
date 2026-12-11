#!/usr/bin/env python3
"""Surveyor's Map of Solana — survey pipeline.

Fetches the Solana ecosystem from CoinGecko, applies a documented survey
boundary, validates the returns, and freezes a dated snapshot JSON.
If the returns are too incomplete to publish honestly, the survey refuses.

Usage:
    python3 src/survey.py            # fetch live, write data/snapshot-*.json + data/latest.json

CoinGecko access: uses COINGECKO_API_KEY from the environment if set
(Pro API). Otherwise falls back to the local custom.coingecko connector
helper, which holds the key in Secure Vault. The key is never written
to disk or printed.
"""
import json
import os
import re
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
HELPER = Path.home() / "workspace/custom-connectors/custom.coingecko/bin/coingecko.py"

ENDPOINT = "/coins/markets"
PARAMS = {
    "vs_currency": "usd",
    "category": "solana-ecosystem",
    "order": "market_cap_desc",
    "per_page": "250",
    "page": "1",
    "sparkline": "false",
    "price_change_percentage": "24h",
}

# ---------------------------------------------------------------------------
# Survey boundary.
# CoinGecko's "solana-ecosystem" category includes assets whose headline
# market cap is NOT Solana's: global stablecoins, tokenised treasuries and
# equities, wrapped/bridged representations of other chains' assets, and
# multichain majors whose home chain is elsewhere. A cadastral survey does
# not map land outside its boundary, so those parcels are excluded here,
# by explicit rule, and every exclusion is recorded in the snapshot.
# ---------------------------------------------------------------------------

# Rule 1: fiat-pegged / tokenised-fund instruments (symbol or id pattern)
FIAT_PATTERNS = [
    r"usd", r"^eur", r"^chf", r"^ausd$", r"^cash", r"xstock", r"tokenized",
    r"^buidl$", r"^ustb$", r"^jaaa$", r"^ousg$", r"^vbill$", r"^acred$",
    r"^brsrv$", r"^paxg$", r"^xaut", r"^xaum$", r"^onyc$", r"^wylds$",
    r"^nopal$", r"^auto$", r"^pst", r"^apx", r"^reusd$", r"^usx$", r"^usyc$",
]
# Rule 2: wrapped / bridged representations of non-Solana assets
WRAPPED_PATTERNS = [
    r"wrapped", r"bridged", r"^wbtc$", r"^cbbtc$", r"^tbtc$", r"^gtbtc$",
    r"^fbtc$", r"solvbtc", r"^unibtc$", r"^lbtc$", r"^soeth$", r"^wxrp$",
    r"^wsol$",
]
# Rule 3: multichain majors whose primary chain / market is not Solana
FOREIGN_IDS = {
    "chainlink", "aave", "ethena", "injective-protocol", "pancakeswap-token",
    "starknet", "olympus", "gatechain-token", "syrupusdc", "instadapp",
    "basic-attention-token", "chiliz", "gala", "apecoin", "zetachain",
    "peaq-2", "ordinals", "baby-doge-coin", "world-liberty-financial",
    "virtual-protocol", "swissborg", "zama", "meta-2-2", "zignaly",
    "hastra-prime", "hastra-wrapped-ylds",
}

MAX_PARCELS = 40          # named parcels on the sheet; the rest aggregate
REFUSAL_MISSING_FRAC = 0.20   # refuse to publish if >20% lack market cap


def exclusion_reason(coin):
    sym, cid = coin["symbol"].lower(), coin["id"].lower()
    if cid in FOREIGN_IDS:
        return "outside boundary: primary market is not Solana"
    for pat in FIAT_PATTERNS:
        if re.search(pat, sym) or re.search(pat, cid):
            return "outside boundary: fiat-pegged or tokenised fund/equity"
    for pat in WRAPPED_PATTERNS:
        if re.search(pat, sym) or re.search(pat, cid):
            return "outside boundary: wrapped/bridged representation"
    return None


def fetch_markets():
    key = os.environ.get("COINGECKO_API_KEY")
    if key:
        qs = "&".join(f"{k}={v}" for k, v in PARAMS.items())
        req = urllib.request.Request(
            f"https://pro-api.coingecko.com/api/v3{ENDPOINT}?{qs}",
            headers={"x-cg-pro-api-key": key, "accept": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read())
    # Local connector helper (key held in Secure Vault, never on disk here)
    args = [sys.executable, str(HELPER), "get", ENDPOINT] + \
           [f"{k}={v}" for k, v in PARAMS.items()]
    out = subprocess.run(args, capture_output=True, text=True, timeout=60)
    payload = json.loads(out.stdout)
    if payload.get("status") != 200:
        raise RuntimeError(f"CoinGecko returned status {payload.get('status')}")
    return payload["body"]


def run_survey():
    now = datetime.now(timezone.utc)
    raw = fetch_markets()
    if not raw:
        raise RuntimeError("CoinGecko returned no rows — survey refused.")

    parcels, excluded = [], []
    for c in raw:
        reason = exclusion_reason(c)
        if reason:
            excluded.append({"id": c["id"], "symbol": c["symbol"].upper(),
                             "market_cap_usd": c.get("market_cap"), "reason": reason})
            continue
        mcap, vol = c.get("market_cap"), c.get("total_volume")
        parcels.append({
            "id": c["id"],
            "symbol": c["symbol"].upper(),
            "name": c["name"],
            "market_cap_usd": mcap,
            "volume_24h_usd": vol,
            "price_usd": c.get("current_price"),
            "change_24h_pct": c.get("price_change_percentage_24h_in_currency"),
            # Elevation = turnover. Missing/zero volume => unsurveyed, never faked.
            "turnover": (vol / mcap) if (mcap and vol) else None,
            "surveyed": bool(mcap and vol),
        })

    missing_mcap = [p for p in parcels if not p["market_cap_usd"]]
    if parcels and len(missing_mcap) / len(parcels) > REFUSAL_MISSING_FRAC:
        refusal = {
            "surveyed_at_utc": now.isoformat(),
            "refused": True,
            "reason": f"{len(missing_mcap)}/{len(parcels)} parcels lack market cap "
                      f"(> {REFUSAL_MISSING_FRAC:.0%} threshold). Sheet not published.",
        }
        DATA.mkdir(parents=True, exist_ok=True)
        (DATA / "refusal-log.json").write_text(json.dumps(refusal, indent=2))
        print(refusal["reason"])
        return None

    parcels = [p for p in parcels if p["market_cap_usd"]]
    parcels.sort(key=lambda p: -p["market_cap_usd"])
    named, rest = parcels[:MAX_PARCELS], parcels[MAX_PARCELS:]
    total = sum(p["market_cap_usd"] for p in parcels)
    aggregate = None
    if rest:
        agg_vol = sum(p["volume_24h_usd"] or 0 for p in rest)
        agg_mcap = sum(p["market_cap_usd"] for p in rest)
        aggregate = {
            "id": "__remainder__", "symbol": "REST",
            "name": f"Remaining {len(rest)} parcels (aggregated)",
            "market_cap_usd": agg_mcap, "volume_24h_usd": agg_vol,
            "price_usd": None, "change_24h_pct": None,
            "turnover": agg_vol / agg_mcap if agg_mcap else None,
            "surveyed": True, "parcel_count": len(rest),
        }

    snapshot = {
        "survey": "Surveyor's Map of Solana",
        "sheet": "SOL-2026-12",
        "surveyed_at_utc": now.isoformat(),
        "source": "CoinGecko Pro API",
        "endpoint": f"GET {ENDPOINT}",
        "params": PARAMS,
        "boundary": "CoinGecko category 'solana-ecosystem', top 250 by market cap, "
                    "excluding fiat-pegged/tokenised instruments, wrapped/bridged "
                    "representations, and multichain majors whose primary market "
                    "is not Solana. Every exclusion is listed below.",
        "parcels_named": named,
        "aggregate_remainder": aggregate,
        "excluded_outside_boundary": excluded,
        "totals": {
            "parcels_in_boundary": len(parcels),
            "parcels_named_on_sheet": len(named),
            "total_mapped_market_cap_usd": total,
            "unsurveyed_parcels": sum(1 for p in named if not p["surveyed"]),
        },
        "notes": [
            "Parcel area is proportional to market cap (USD) at survey time.",
            "Elevation is turnover = 24h volume / market cap.",
            "Liquid-staking parcels (e.g. JITOSOL, MSOL) subdivide staked SOL; "
            "their area overlaps the SOL estate and is not additive supply.",
            "Parcels with missing/zero 24h volume are hatched 'unsurveyed': "
            "elevation unknown, never estimated.",
        ],
    }
    DATA.mkdir(parents=True, exist_ok=True)
    stamp = now.strftime("%Y%m%d-%H%M")
    path = DATA / f"snapshot-{stamp}.json"
    path.write_text(json.dumps(snapshot, indent=2))
    (DATA / "latest.json").write_text(json.dumps(snapshot, indent=2))
    print(f"Survey frozen: {path}")
    print(f"Parcels in boundary: {len(parcels)}  named: {len(named)}  "
          f"total mapped: ${total:,.0f}  unsurveyed: {snapshot['totals']['unsurveyed_parcels']}")
    for p in named[:10]:
        t = f"{p['turnover']:.3f}" if p["turnover"] is not None else "unsurveyed"
        print(f"  {p['symbol']:10s} ${p['market_cap_usd']:>14,.0f}  turnover {t}")
    return snapshot


if __name__ == "__main__":
    run_survey()
