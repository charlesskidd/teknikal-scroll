#!/usr/bin/env python3
"""Bangun data/cards.json dari data asli situs Analisis Teknikal.

Contoh:
  python3 build.py
  python3 build.py --source /path/ke/analisis-teknikal --per-market 30
  python3 build.py --all
"""
import argparse
import datetime as dt
import json
import math
import os
from pathlib import Path
from zoneinfo import ZoneInfo

from guides import build_guides

ROOT = Path(__file__).resolve().parent
BASE = "https://charlesskidd.github.io/analisis-teknikal/"
MARKETS = {"idx": "IDX", "us": "US", "crypto": "Kripto", "fx": "Forex", "global": "Global"}
BIAS = {"bullish": "Bullish", "bearish": "Bearish", "netral": "Netral",
        "b": "Bullish", "r": "Bearish", "n": "Netral"}
DASH = {
    "ema": "EMA Cross 20/50/200", "ema21": "21 EMA & Loss of 21 EMA",
    "rsi": "RSI 14", "macd": "MACD", "macdw": "HTF MACD Mingguan",
    "bb": "Bollinger Bands", "stoch": "Stochastic & ADX / DI Cross",
    "fib": "Fibonacci Retracement", "fibjt": "Struktur Pola & Fibonacci JT",
    "ichimoku": "Ichimoku Cloud", "dijt": "DI Cross JT",
}
# Padanan simbol antara pasar spesifik dan dashboard Indeks Global.
FX_GLOBAL = {
    "EURUSD": "EURUSD=X", "USDJPY": "JPY=X", "USDIDR": "IDR=X",
    "GBPUSD": "GBPUSD=X",
}
BARS = 50


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def decode(s):
    """Dekode format OHLCV hex-delta milik analisis-teknikal."""
    parts = s.split("|")
    scale = 10 ** int(parts[0])
    ts = [int(parts[1], 16)]
    if parts[2]:
        for d in parts[2].split(","):
            ts.append(ts[-1] + int(d, 16))
    vals = parts[3].split(",")
    vols = parts[4].split(",") if len(parts) > 4 and parts[4] else []
    rows, prev = [], 0
    for i, t in enumerate(ts):
        dc, do, dh, dl = (int(x, 16) for x in vals[i * 4:i * 4 + 4])
        c = dc if i == 0 else prev + dc
        o = c + do
        hi = max(o, c) + dh
        lo = min(o, c) - dl
        v = int(vols[i], 16) if i < len(vols) and vols[i] else 0
        rows.append([t, o / scale, hi / scale, lo / scale, c / scale, v])
        prev = c
    return rows


def ema(values, n):
    out = [None] * len(values)
    if len(values) < n:
        return out
    prev = sum(values[:n]) / n
    out[n - 1] = prev
    k = 2 / (n + 1)
    for i in range(n, len(values)):
        prev = values[i] * k + prev * (1 - k)
        out[i] = prev
    return out


def sig_round(x, digits=7):
    if x is None or not isinstance(x, (int, float)):
        return None
    if not math.isfinite(x):
        return None
    if x == 0:
        return 0
    return round(x) if abs(x) >= 10 ** digits else float(f"{x:.{digits}g}")


def fmt(x, p=2):
    if x is None:
        return "—"
    s = f"{x:,.{p}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def signal_label(g):
    bull = g.get("s") == "bull"
    labels = {
        "di": ("DI Cross JT Bullish", "DI Cross JT Bearish"),
        "e21": ("Di Atas 21 EMA", "Di Bawah 21 EMA"),
        "gx": ("Golden Cross", "Death Cross"),
        "ichi": ("Tembus Atas Awan Ichimoku", "Tembus Bawah Awan Ichimoku"),
        "macd": ("MACD Cross Bullish", "MACD Cross Bearish"),
        "rsi": ("RSI Oversold", "RSI Overbought"),
        "vol": ("Lonjakan Volume Naik", "Lonjakan Volume Turun"),
    }
    pair = labels.get(g.get("k"))
    return pair[0 if bull else 1] if pair else g.get("k", "")


def local_day(t, tz):
    try:
        zone = ZoneInfo(tz or "UTC")
    except Exception:
        zone = dt.timezone.utc
    return dt.datetime.fromtimestamp(t, zone).date().isoformat()


def aligned_rows(source, market_key, market, asset, date):
    slug = market.get("slugs", {}).get(asset["sym"]) or asset["slug"]
    path = source / "data" / "ohlcv" / market_key / f"{slug}.json"
    obj = load(path)
    tz = obj.get("tz") or asset.get("tz") or "UTC"
    encoded = obj.get("tf", {}).get("1d")
    if not encoded:
        return None
    rows = decode(encoded)
    days = [local_day(r[0], tz) for r in rows]
    # Samakan tanggal akhir grafik dengan tanggal harga yang ditampilkan.
    if days and days[-1] != date:
        matches = [i for i, d in enumerate(days) if d == date]
        if matches:
            end = matches[-1] + 1
            rows, days = rows[:end], days[:end]
        else:
            utc = [dt.datetime.fromtimestamp(r[0], dt.timezone.utc).date().isoformat() for r in rows]
            matches = [i for i, d in enumerate(utc) if d == date]
            if matches:
                end = matches[-1] + 1
                rows, days = rows[:end], utc[:end]
            else:
                # Data pasar harian adalah sumber tanggal cadangan yang jelas.
                md = asset.get("dates", [])
                if date not in md:
                    return None
                end = md.index(date) + 1
                days = md[:end]
                rows = [[0, asset["o"][i], asset["h"][i], asset["l"][i], asset["c"][i], None]
                        for i in range(end)]
    if len(rows) < 2:
        return None
    return rows, days, int(encoded.split("|")[0])


def make_card(source, m, market, asset, sc, w, kes, dashboards):
    price = sc["last"]
    date = sc["date"]
    # Watchlist memakai tanggal lokal pasar; screener dapat memakai tanggal UTC.
    if w.get("last") == price and w.get("date"):
        date = w["date"]
    aligned = aligned_rows(source, m, market, asset, date)
    if aligned is None:
        return None
    rows, days, dec = aligned
    tfs = (kes or {}).get("tf", {})
    # Jangan mencampur indikator dari timeframe jika tanggal harga berbeda.
    daily = tfs.get("1d", {})
    bias = BIAS.get(w.get("cons"))
    if not bias:
        bias = BIAS.get(daily.get("s"), "Netral")
    closes = [r[4] for r in rows]
    e21, e50 = ema(closes, 21), ema(closes, 50)
    p = sc.get("p", asset.get("p", 2))

    bb = None
    if len(closes) >= 20:
        tail = closes[-20:]
        mid = sum(tail) / 20
        sd = math.sqrt(sum((x - mid) ** 2 for x in tail) / 20)
        bb = {"u": sig_round(mid + 2 * sd), "m": sig_round(mid), "l": sig_round(mid - 2 * sd),
              "bw": round(4 * sd / mid * 100, 2) if mid else None, "derived": True}

    sym = asset["sym"]
    candidates = [sym]
    if m == "fx":
        candidates.append(FX_GLOBAL.get(asset.get("tick"), ""))
    dash = []
    seen = set()
    for key, label in DASH.items():
        entries = dashboards[key]
        entry = next((entries[c] for c in candidates if c and c in entries), None)
        if not entry:
            continue
        v = entry.get("V", {}).get(key)
        if not v:
            continue
        dash.append({"k": key, "label": label, "v": BIAS.get(v.get("v"), "Netral"),
                     "note": v.get("note", ""), "date": entry.get("dates", [None])[-1]})
        if key == "bb" and entry.get("dates", [None])[-1] == date:
            vals = v.get("vals", {})
            bb = {"u": vals.get("Upper"), "m": vals.get("Middle"), "l": vals.get("Lower"),
                  "bw": vals.get("Bandwidth"), "derived": False}

    timeframes = {}
    for tf in ["4h", "1d", "1w", "1M"]:
        t = tfs.get(tf)
        if t:
            timeframes[tf] = {k: t[k] for k in
                              ["s", "v", "c", "chg", "e21", "e50", "pdi", "mdi", "adx",
                               "macd", "sig", "hist", "rsi", "sa", "sb", "t"] if k in t}
            timeframes[tf]["s"] = BIAS.get(t.get("s"), "Netral")

    rsi = daily.get("rsi")
    macd = daily.get("macd")
    macds = daily.get("sig")
    adx = daily.get("adx")
    observations = [f"Konsensus {bias} ({w.get('cb', 0)} bullish, {w.get('cr', 0)} bearish, {w.get('cn', 0)} netral)."]
    if daily.get("e21") is not None and daily.get("e50") is not None:
        a21, a50 = daily["e21"], daily["e50"]
        if price > a21 and price > a50:
            observations.append("Harga bertahan di atas EMA 21 dan EMA 50.")
        elif price < a21 and price < a50:
            observations.append("Harga berada di bawah EMA 21 dan EMA 50.")
        else:
            observations.append("Harga berada di antara EMA 21 dan EMA 50.")
    if rsi is not None:
        if rsi >= 70:
            observations.append(f"RSI {fmt(rsi, 1)} menunjukkan overbought.")
        elif rsi <= 30:
            observations.append(f"RSI {fmt(rsi, 1)} menunjukkan oversold.")
        elif rsi > 55:
            observations.append(f"RSI {fmt(rsi, 1)} menunjukkan momentum positif.")
        elif rsi < 45:
            observations.append(f"RSI {fmt(rsi, 1)} menunjukkan momentum lemah.")
        else:
            observations.append(f"RSI {fmt(rsi, 1)} berada di area tengah.")

    start = max(0, len(rows) - BARS)
    candles = []
    for i in range(start, len(rows)):
        _, o, h, l, c, v = rows[i]
        candles.append([days[i], o, h, l, c])
    # Gunakan volume bila tersedia.
    has_vol = any((r[5] or 0) > 0 for r in rows[start:])
    recent = [
        {"label": signal_label(g), "s": "Bullish" if g.get("s") == "bull" else "Bearish",
         "d": g.get("d"), "note": g.get("note", "")}
        for g in sorted(sc.get("sig", []), key=lambda g: g.get("d", ""), reverse=True)
    ]
    card = {
        "id": f"s-{m}-{asset['slug']}",
        "type": "signal", "m": m, "market": MARKETS[m],
        "sym": sym, "tick": sc.get("tick") or asset.get("tick") or sym,
        "name": asset["name"], "cur": asset.get("cur", ""), "p": p,
        "price": price, "chg": sc["chg"], "date": date,
        "bias": bias, "votes": [w.get("cb", 0), w.get("cr", 0), w.get("cn", 0)],
        "takeaway": " ".join(observations),
        "url": BASE + f"chart/{m}.html",
        "conclusion": BASE + f"kesimpulan-{m}.html",
        "candles": candles,
        "e21": [sig_round(x) for x in e21[start:]],
        "e50": [sig_round(x) for x in e50[start:]],
        "bb": bb,
        "tf": timeframes,
        "signals": recent,
        "dash": dash,
        "support": min(r[3] for r in rows[start:]),
        "resistance": max(r[2] for r in rows[start:]),
    }
    if has_vol:
        card["vol"] = [r[5] for r in rows[start:]]
    return card


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", default=os.environ.get(
        "ANALISIS_TEKNIKAL_DIR", str(ROOT.parent / "footer-repos" / "analisis-teknikal")))
    ap.add_argument("--per-market", type=int, default=20)
    ap.add_argument("--all", action="store_true", help="Sertakan seluruh aset")
    args = ap.parse_args()
    source = Path(args.source)
    data = source / "data"
    home = load(data / "home.json")
    screener = {(a["m"], a["sym"]): a for a in load(data / "pages" / "screener.json")["assets"]}
    watch = {(a["m"], a["sym"]): a for a in load(data / "pages" / "watchlist.json")}
    dashboards = {k: {a["sym"]: a for a in load(data / "dashboards" / f"{k}.json")} for k in DASH}

    per_market = {}
    skipped = []
    for m in MARKETS:
        market = load(data / "markets" / f"{m}.json")
        kes = {a["sym"]: a for a in load(data / "pages" / f"kesimpulan-{m}.json")["assets"]}
        assets = market["assets"]
        if args.all:
            chosen = list(assets)
        else:
            groups = {b: [] for b in ["bullish", "bearish", "netral"]}
            for a in assets:
                w = watch.get((m, a["sym"]))
                if w:
                    groups.setdefault(w.get("cons", "netral"), []).append(a)
            # Aset pertama tetap aset paling dikenal, lalu seimbangkan tiap bias.
            chosen = []
            if assets:
                chosen.append(assets[0])
            while len(chosen) < min(args.per_market, len(assets)):
                added = False
                for b in groups:
                    while groups[b] and groups[b][0] in chosen:
                        groups[b].pop(0)
                    if groups[b] and len(chosen) < args.per_market:
                        chosen.append(groups[b].pop(0))
                        added = True
                if not added:
                    break
        cards = []
        for a in chosen:
            key = (m, a["sym"])
            if key not in screener or key not in watch:
                skipped.append(f"{m}|{a['sym']}")
                continue
            c = make_card(source, m, market, a, screener[key], watch[key], kes.get(a["sym"]), dashboards)
            if c is None:
                skipped.append(f"{m}|{a['sym']}")
            else:
                cards.append(c)
        per_market[m] = cards

    signals = []
    for i in range(max((len(v) for v in per_market.values()), default=0)):
        for m in MARKETS:
            if i < len(per_market[m]):
                signals.append(per_market[m][i])

    guides = build_guides(BASE, dashboards, load(data / "pages" / "makro.json"))
    mixed = []
    gi = 0
    for i, s in enumerate(signals):
        mixed.append(s)
        if (i + 1) % 3 == 0 and gi < len(guides):
            mixed.append(guides[gi])
            gi += 1
    mixed.extend(guides[gi:])

    dates = sorted({s["date"] for s in signals})
    output = {
        "meta": {
            "source": BASE, "updated": home.get("updated"),
            "dateFrom": dates[0] if dates else None, "dateTo": dates[-1] if dates else None,
            "signals": len(signals), "guides": len(guides), "bars": BARS,
        },
        "cards": mixed,
    }
    ids = [c["id"] for c in mixed]
    if len(ids) != len(set(ids)):
        raise SystemExit("ID kartu duplikat")
    out = ROOT / "data" / "cards.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(output, ensure_ascii=False, separators=(',', ':'), allow_nan=False) + chr(10),
                   encoding="utf-8")
    print(f"{len(signals)} sinyal + {len(guides)} panduan -> {out} ({out.stat().st_size / 1024:.0f} KB)")
    if skipped:
        print("Dilewati karena data tidak lengkap:", ", ".join(skipped))


if __name__ == "__main__":
    main()
