#!/usr/bin/env python3
"""Diff two survey snapshots into a published change log.

Usage: python3 src/changelog.py data/snapshot-A.json data/snapshot-B.json
Writes output/change-log.md and output/change-log.json.
Reports parcels that grew/shrank (market cap), elevation changes,
rank overtakes, new parcels entering the named sheet, and parcels
that became unsurveyed. Nothing is interpolated: only measured values.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def fmt(v):
    return f"${v/1e9:.2f}B" if v >= 1e9 else f"${v/1e6:.0f}M"


def diff(old, new):
    o = {p["id"]: p for p in old["parcels_named"]}
    n = {p["id"]: p for p in new["parcels_named"]}
    o_rank = {pid: i + 1 for i, pid in enumerate(o)}
    n_rank = {pid: i + 1 for i, pid in enumerate(n)}
    entries = []
    for pid, p in n.items():
        if pid not in o:
            entries.append({"type": "entered_sheet", "symbol": p["symbol"],
                            "detail": f"{p['symbol']} entered the named sheet at "
                                      f"#{n_rank[pid]} ({fmt(p['market_cap_usd'])})."})
            continue
        q = o[pid]
        chg = (p["market_cap_usd"] / q["market_cap_usd"] - 1) * 100
        if abs(chg) >= 1.0:
            verb = "grew" if chg > 0 else "shrank"
            entries.append({"type": verb, "symbol": p["symbol"], "pct": round(chg, 2),
                            "detail": f"{p['symbol']} {verb} {chg:+.1f}% "
                                      f"({fmt(q['market_cap_usd'])} → {fmt(p['market_cap_usd'])})."})
        if q["surveyed"] and not p["surveyed"]:
            entries.append({"type": "became_unsurveyed", "symbol": p["symbol"],
                            "detail": f"{p['symbol']} returned no 24h volume — "
                                      f"now hatched unsurveyed."})
        elif p["surveyed"] and not q["surveyed"]:
            entries.append({"type": "surveyed_again", "symbol": p["symbol"],
                            "detail": f"{p['symbol']} returned volume again — "
                                      f"elevation {p['turnover']:.3f}."})
        elif p["surveyed"] and q["surveyed"] and q["turnover"]:
            e = (p["turnover"] / q["turnover"] - 1) * 100
            if abs(e) >= 25:
                entries.append({"type": "elevation", "symbol": p["symbol"], "pct": round(e, 1),
                                "detail": f"{p['symbol']} elevation {q['turnover']:.3f} → "
                                          f"{p['turnover']:.3f} ({e:+.0f}%)."})
    for pid, p in o.items():
        if pid not in n:
            entries.append({"type": "left_sheet", "symbol": p["symbol"],
                            "detail": f"{p['symbol']} left the named sheet "
                                      f"(was #{o_rank[pid]})."})
    # overtakes: pairs whose rank order flipped
    common = [pid for pid in n if pid in o]
    for i, a in enumerate(common):
        for b in common[i + 1:]:
            if (o_rank[a] - o_rank[b]) * (n_rank[a] - n_rank[b]) < 0:
                winner = a if n_rank[a] < n_rank[b] else b
                loser = b if winner == a else a
                entries.append({"type": "overtook", "symbol": n[winner]["symbol"],
                                "detail": f"{n[winner]['symbol']} overtook {n[loser]['symbol']} "
                                          f"(now #{n_rank[winner]} vs #{n_rank[loser]})."})
    total_old = old["totals"]["total_mapped_market_cap_usd"]
    total_new = new["totals"]["total_mapped_market_cap_usd"]
    return {
        "from_utc": old["surveyed_at_utc"], "to_utc": new["surveyed_at_utc"],
        "total_mapped_old_usd": total_old, "total_mapped_new_usd": total_new,
        "total_change_pct": round((total_new / total_old - 1) * 100, 2),
        "entries": entries,
    }


def main():
    old = json.loads(Path(sys.argv[1]).read_text())
    new = json.loads(Path(sys.argv[2]).read_text())
    log = diff(old, new)
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    (out / "change-log.json").write_text(json.dumps(log, indent=2))
    lines = [
        "# Re-survey change log",
        "",
        f"From {log['from_utc']} to {log['to_utc']}.",
        f"Total mapped estate {fmt(log['total_mapped_old_usd'])} → "
        f"{fmt(log['total_mapped_new_usd'])} ({log['total_change_pct']:+.2f}%).",
        "",
    ]
    lines += [f"- {e['detail']}" for e in log["entries"]] or \
             ["- No material changes between surveys."]
    lines += ["", "Data by CoinGecko. Only measured values are reported; "
                  "nothing is interpolated."]
    (out / "change-log.md").write_text("\n".join(lines) + "\n")
    print(f"Change log: {len(log['entries'])} entries, "
          f"total {log['total_change_pct']:+.2f}%")


if __name__ == "__main__":
    main()
