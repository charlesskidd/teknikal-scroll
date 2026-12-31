#!/usr/bin/env python3
"""Kartu panduan bergambar; seluruh diagram panduan adalah ilustrasi edukatif."""
import json
import math
from html import escape
from pathlib import Path
from urllib.parse import urljoin

G, R, B = "var(--up)", "var(--down)", "var(--accent)"
Y, P, M = "var(--gold)", "var(--purple)", "var(--muted)"


class D:
    def __init__(self):
        self.parts = []
        for y in (35, 75, 115, 155):
            self.parts.append(f'<line x1="8" x2="332" y1="{y}" y2="{y}" class="gridline"/>')

    def line(self, pts, c=B, w=2.2, dash=False, label=None):
        ds = ' stroke-dasharray="5 4"' if dash else ""
        ps = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.parts.append(f'<polyline points="{ps}" fill="none" stroke="{c}" stroke-width="{w}" '
                          f'stroke-linecap="round" stroke-linejoin="round"{ds}/>')
        return self

    def h(self, y, text="", c=M, x1=10, x2=330, right=True, dash=True):
        self.line([(x1, y), (x2, y)], c, 1.2, dash)
        if text:
            self.t(x2 - 2 if right else x1 + 2, y - 5, text, c, "end" if right else "start")
        return self

    def t(self, x, y, s, c="var(--text)", anchor="middle", size=11):
        self.parts.append(f'<text x="{x}" y="{y}" fill="{c}" text-anchor="{anchor}" '
                          f'font-size="{size}" font-weight="600">{escape(str(s))}</text>')
        return self

    def rect(self, x, y, w, h, c=B, op=.16):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{c}" opacity="{op}"/>')
        return self

    def area(self, top, bottom, c=G, op=.22):
        pts = list(top) + list(reversed(bottom))
        ps = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.parts.append(f'<polygon points="{ps}" fill="{c}" opacity="{op}"/>')
        return self

    def dot(self, x, y, c=Y):
        self.parts.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{c}" stroke="var(--surface)" stroke-width="2"/>')
        return self

    def candle(self, x, o, c, hi=None, lo=None, w=12):
        hi = min(o, c) - 9 if hi is None else hi
        lo = max(o, c) + 9 if lo is None else lo
        col = G if c <= o else R
        self.line([(x, hi), (x, lo)], col, 1.6)
        self.parts.append(f'<rect x="{x-w/2:.1f}" y="{min(o,c):.1f}" width="{w}" '
                          f'height="{max(2,abs(c-o)):.1f}" rx="1" fill="{col}"/>')
        return self

    def candles(self, knots, n=30):
        vals = interp(knots, n)
        prev = vals[0][1] + 4
        step = (knots[-1][0] - knots[0][0]) / n
        for x, y in vals:
            self.candle(x, prev, y, min(prev, y) - 4 - (int(x) % 4), max(prev, y) + 4 + (int(x) % 3),
                        max(3, step * .58))
            prev = y
        return self

    def svg(self, title):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 340 176" role="img" '
                f'aria-label="Ilustrasi {escape(title, quote=True)}" class="chart-svg">'
                + "".join(self.parts) + "</svg>")


def interp(knots, n=60):
    out = []
    x0, x1 = knots[0][0], knots[-1][0]
    j = 0
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        while j < len(knots) - 2 and x > knots[j + 1][0]:
            j += 1
        a, b = knots[j], knots[j + 1]
        f = (x - a[0]) / (b[0] - a[0])
        out.append((x, a[1] + (b[1] - a[1]) * f))
    return out


def smooth(fn, x0=12, x1=328, n=60):
    return [(x0 + (x1 - x0) * i / (n - 1), fn(i / (n - 1))) for i in range(n)]


def diagram(k):
    d = D()
    if k == "ema":
        d.candles([(18, 139), (65, 128), (105, 120), (150, 96), (200, 99), (250, 62), (320, 32)])
        d.line(smooth(lambda t: 151 - 119 * t), B)
        d.line(smooth(lambda t: 119 - 62 * t), Y)
        d.line(smooth(lambda t: 133 - 117 * t ** .75), P, 1.6, True)
        # EMA 20 memotong EMA 50 di t = 32/57.
        cross_t = 32 / 57
        cx, cy = 12 + 316 * cross_t, 119 - 62 * cross_t
        d.dot(cx, cy).t(122, 35, "Golden Cross: 50 / 200", B)
        d.t(14, 170, "EMA 50", B, "start").t(100, 170, "EMA 200", Y, "start").t(190, 170, "EMA 20 (putus-putus)", P, "start")
    elif k == "ema21":
        d.candles([(18, 45), (70, 48), (115, 62), (165, 92), (215, 125), (265, 112), (320, 142)])
        d.line(smooth(lambda t: 58 + 57 * t), B)
        d.dot(151, 83).t(154, 30, "Loss of 21 EMA", R)
        d.t(315, 106, "EMA 21", B, "end").t(320, 170, "Penutupan di bawah EMA mengonfirmasi pelemahan", M, "end", 10)
    elif k == "rsi":
        d.line([(15, 78), (55, 61), (90, 40), (135, 72), (180, 33), (220, 65), (270, 25), (325, 53)], B)
        d.line([(90, 34), (270, 19)], R, 1.3, True)
        d.t(12, 16, "Harga: puncak makin tinggi", B, "start", 10)
        d.h(108, "", R, 10, 330)
        d.t(328, 105, "70", R, "end", 9)
        d.h(153, "", G, 10, 330)
        d.t(328, 151, "30", G, "end", 9)
        d.line([(15, 143), (55, 130), (90, 111), (135, 145), (180, 121), (220, 145), (270, 130), (325, 145)], Y)
        d.line([(90, 108), (270, 127)], R, 1.3, True)
        d.t(326, 171, "RSI: puncak makin rendah → divergensi bearish", Y, "end", 10)
    elif k == "macd":
        for i in range(40):
            t = i / 39
            x = 14 + t * 310
            v = 30 * math.sin((t - .38) * math.pi * 1.5)
            d.rect(x, 88 - max(v, 0), 5, max(1, abs(v)), G if v >= 0 else R, .45)
        d.h(88, "0", M, right=False)
        d.line(smooth(lambda t: 105 - 55 * t - 22 * math.sin(t * 2 * math.pi)), B)
        d.line(smooth(lambda t: 103 - 40 * t - 10 * math.sin(t * 2 * math.pi - .6)), Y)
        d.t(15, 20, "MACD", B, "start").t(80, 20, "Signal", Y, "start").t(150, 20, "Histogram", G, "start")
        d.t(326, 170, "MACD 12 / 26 / 9", M, "end", 10)
    elif k == "macdw":
        d.h(135,"0",M,right=False)
        d.line([(14, 151), (55, 148), (95, 145), (137, 132), (180, 111), (225, 85), (270, 62), (325, 48)], B)
        d.line([(14, 125), (55, 127), (95, 130), (137, 132), (180, 126), (225, 112), (270, 94), (325, 78)], Y)
        d.dot(137, 132).t(137, 158, "Bull Cross mingguan", G)
        d.t(325, 126, "Garis nol", M, "end", 10)
        d.t(15, 20, "MACD mingguan", B, "start", 10).t(125, 20, "Signal", Y, "start", 10)
    elif k == "bb":
        mid = smooth(lambda t: 95 - (0 if t < .58 else (t - .58) * 155))
        up, lo, price = [], [], []
        for i, (x, y) in enumerate(mid):
            t = i / (len(mid) - 1)
            width = 39 - 75 * t if t < .4 else (9 if t < .58 else 9 + (t - .58) * 75)
            up.append((x, y - width)); lo.append((x, y + width))
            price.append((x, y + width * .65 * math.sin(t * 35)))
        d.area(up, lo, B, .12).line(up, B, 1.5).line(lo, B, 1.5).line(mid, Y, 1.3, True).line(price, G, 2.2)
        d.t(155, 145, "Squeeze", Y).t(326, 165, "Ekspansi breakout", G, "end")
    elif k == "stoch":
        d.h(35, "80", R).h(130, "20", G)
        d.line(smooth(lambda t: 85 + 64 * math.cos(t * math.pi * 2.2)), B)
        d.line(smooth(lambda t: 85 + 52 * math.cos((t - .06) * math.pi * 2.2)), Y)
        d.line(smooth(lambda t: 100 - 35 * t), P, 1.6, True)
        d.t(15, 18, "%K", B, "start").t(65, 18, "%D", Y, "start").t(115, 18, "ADX", P, "start")
        d.t(325, 170, "Persilangan dari area oversold", G, "end", 10)
    elif k == "fib":
        d.rect(10, 97, 320, 7, Y, .30)
        for lv in [0, .236, .382, .5, .618, .786, 1]:
            y = 28 + lv * 112
            d.line([(10, y), (330, y)], M, .8, True)
            # Label diletakkan di sisi kanan.
            d.t(328, y - 2, f"{lv:.3f}".rstrip("0").rstrip(".").replace(".", ",") if lv else "0", M, "end", 9)
        d.line([(16, 140), (48, 116), (65, 124), (112, 65), (135, 75), (180, 28),
                (210, 62), (224, 53), (250, 97), (275, 70), (296, 45)], B, 2.5)
        d.dot(250, 97, Y).t(172, 168, "Pullback 0,618 lalu memantul", Y)
        d.t(16, 168, "Swing Low", M, "start", 10)
        d.t(180, 18, "Swing High", M, "middle", 10)
    elif k == "fibjt":
        d.h(76, "Neckline / support", Y, right=False)
        d.candles([(16, 130), (65, 65), (95, 32), (140, 76), (185, 33), (225, 65), (255, 88), (278, 76), (322, 139)])
        d.t(95, 18, "Puncak 1").t(185, 18, "Puncak 2")
        d.h(145, "Ekstensi 1,272", R, 255, 330, right=True)
        d.dot(246, 77, R)
        d.t(15, 169, "Double top → breakdown", R, "start", 10)
    elif k == "ichimoku":
        a = smooth(lambda t: 106 - 35 * t + 5 * math.sin(t * 5))
        b = smooth(lambda t: 83 - 8 * t)
        d.area(b[:29], a[:29], R, .2)
        d.area(a[28:], b[28:], G, .23)
        d.line(a, G, 1.2).line(b, R, 1.2)
        d.candles([(16, 142), (65, 128), (110, 135), (155, 103), (190, 82), (230, 60), (270, 39)], 25)
        d.line(smooth(lambda t: 140 - 103 * t, 16, 270), B, 1.5)
        d.line(smooth(lambda t: 130 - 80 * t, 16, 270), Y, 1.5)
        d.t(278, 25, "Kumo breakout", G).dot(187, 88, G)
        d.t(12, 170, "Tenkan", B, "start", 10).t(80, 170, "Kijun", Y, "start", 10).t(145, 170, "Awan Kumo", G, "start", 10)
    elif k == "dijt":
        d.h(100, "ADX 25", M, right=True)
        d.line(smooth(lambda t: 145 - 105 / (1 + math.exp(-(t - .35) * 12))), G)
        d.line(smooth(lambda t: 60 + 80 / (1 + math.exp(-(t - .35) * 10))), R)
        d.line(smooth(lambda t: 135 - 65 * t), Y, 2, True)
        ts = [i / 1000 for i in range(1001)]
        diff = lambda t: (145 - 105 / (1 + math.exp(-(t - .35) * 12))) - (60 + 80 / (1 + math.exp(-(t - .35) * 10)))
        ct = min(ts, key=lambda t: abs(diff(t)))
        di_x = 12 + 316 * ct
        di_y = 60 + 80 / (1 + math.exp(-(ct - .35) * 10))
        d.dot(di_x, di_y).t(125, 150, "+DI memotong ke atas −DI", G)
        d.t(14, 20, "+DI", G, "start").t(65, 20, "−DI", R, "start").t(116, 20, "ADX 14", Y, "start")
    elif k == "sr":
        d.rect(10, 43, 320, 12, R, .18).rect(10, 125, 320, 12, G, .18)
        d.t(14, 36, "Resistance", R, "start").t(14, 153, "Support", G, "start")
        d.line([(16, 112), (45, 132), (90, 49), (135, 130), (180, 48), (220, 108),
                (250, 30), (280, 48), (320, 18)], B, 2.5)
        d.dot(280, 48, G).t(326, 76, "Retest: resistance", G, "end").t(326, 90, "menjadi support", G, "end")
    elif k == "candle":
        d.candle(36, 35, 70, 27, 76, 14).candle(66, 70, 105, 64, 111, 14)
        d.candle(98, 113, 105, 100, 145, 16).candle(128, 105, 75, 69, 110, 14)
        d.t(83, 168, "Hammer", G)
        d.candle(183, 40, 72, 33, 78, 14).candle(211, 72, 100, 66, 106, 14)
        d.candle(247, 68, 137, 60, 143, 16)
        d.candle(280, 140, 55, 48, 146, 18).candle(310, 57, 32, 26, 63, 14)
        d.t(253, 168, "Bullish Engulfing", G)
        d.line([(153, 20), (153, 160)], M, 1, True)
    elif k == "risk":
        d.rect(15, 28, 310, 66, G, .16).rect(15, 94, 310, 33, R, .22)
        d.h(28, "Target +2R", G).h(94, "Entry", B, dash=False).h(127, "Stop Loss −1R", R)
        d.line([(20, 120), (55, 108), (85, 116), (125, 94), (158, 103), (194, 74), (225, 80), (270, 43), (310, 28)], "var(--text)", 2)
        d.t(170, 160, "Risiko 1R  :  Potensi hasil 2R", M)
    elif k == "mtf":
        rows = [
            ("1W", G, [60, 54, 56, 43, 46, 32, 35, 24], "Arah besar"),
            ("1D", B, [99, 88, 82, 93, 100, 94, 85, 78], "Pullback"),
            ("4H", Y, [151, 143, 155, 140, 145, 130, 135, 124], "Pemicu"),
        ]
        d.line([(10, 68), (330, 68)], M, .7)
        d.line( [(10, 114), (330, 114)], M, .7)
        for label, col, vals, note in rows:
            d.t(12, vals[0] - 5, label, col, "start", 12)
            pts = [(55 + i * 29, v) for i, v in enumerate(vals)]
            d.candles(pts, 16)
            d.line(pts, col, 1.3)
            d.t(330, sum(vals)/len(vals), note, col, "end", 10)
    elif k == "macro":
        items = [("Awal ekspansi", "Teknologi", B, 78), ("Ekspansi", "Industri", G, 104),
                 ("Akhir siklus", "Energi", Y, 88), ("Perlindungan", "Utilitas", P, 66)]
        for i, (phase, name, col, h) in enumerate(items):
            x = 15 + i * 81
            d.rect(x, 130 - h, 64, h, col, .75)
            d.t(x + 32, 148, name, col, "middle", 10)
            d.t(x + 32, 164, phase, M, "middle", 9)
            if i < 3:
                d.t(x + 73, 67, "→", M)
        d.t(170, 15, "Contoh siklus rotasi sektor (bukan aturan tetap)", M, "middle", 10)
    elif k == "elliott":
        pts = [(15, 115), (60, 78), (95, 98), (165, 35), (195, 57), (235, 22), (270, 78), (292, 58), (326, 120)]
        d.line(pts[:6], G, 2.5).line(pts[5:], R, 2.5)
        for (x, y), s, off in zip(pts[1:], ["1", "2", "3", "4", "5", "A", "B", "C"],
                                  [-8, 17, -8, 17, -8, 17, -8, 17]):
            d.t(x, y + off, s, "var(--text)", size=12)
        d.t(125, 165, "Impuls 1–5", G).t(285, 165, "Koreksi A–B–C", R)
    elif k == "harmonic":
        d.rect(205, 113, 120, 25, Y, .23)
        pts = [(18, 137), (78, 32), (132, 96), (190, 65), (245, 126), (320, 48)]
        d.line(pts[:5], B, 2.5).line(pts[4:], G, 2.5, True)
        d.line([pts[0], pts[2], pts[4]], M, 1, True)
        for (x, y), s, off in zip(pts[:5], "XABCD", [17, -9, 17, -9, 22]):
            d.t(x, y+off, s)
        d.t(326, 108, "PRZ D: 0,786 XA", Y, "end", 10)
        d.t(105, 45, "B 0,618 XA", M, "start", 10)
    elif k == "hs":
        pts = [(14, 142), (42, 105), (68, 66), (98, 108), (143, 26), (187, 108),
               (227, 65), (263, 109), (285, 102), (324, 155)]
        d.h(108, "", Y, 55, 328)
        d.line(pts, B, 2.5)
        d.t(68, 52, "Bahu kiri", M).t(143, 17, "Kepala").t(227, 51, "Bahu kanan", M)
        d.t(16, 100, "Neckline", Y, "start", 10)
        d.dot(263, 109, R).t(100, 160, "Konfirmasi: tutup di bawah neckline", R, "middle", 10)
    elif k == "triangle":
        d.line([(18, 48), (250, 48)], R, 1.5, True)
        d.line([(18, 145), (265, 43)], G, 1.5, True)
        d.line([(18, 140), (52, 48), (88, 114), (125, 48), (158, 87), (190, 48),
                (215, 65), (245, 48), (275, 25), (298, 43), (325, 18)], B, 2.5)
        d.t(18, 36, "Resistance mendatar", R, "start")
        d.t(326, 165, "Breakout + volume", G, "end")
    elif k == "checklist":
        items = ["1. Bias timeframe besar", "2. Zona kunci & konfluensi", "3. Pemicu entry terkonfirmasi",
                 "4. Stop loss & ukuran posisi", "5. Risk-reward minimal 1 : 2"]
        for i, s in enumerate(items):
            y = 15 + i * 31
            d.rect(22, y, 296, 25, G if i % 2 == 0 else B, .13)
            d.t(34, y + 17, s, "var(--text)", "start", 12)
            d.t(303, y + 17, "✓", G, "end", 13)
    elif k == "trailing":
        d.candles([(16, 140), (65, 108), (100, 120), (155, 78), (190, 91), (245, 48), (275, 60), (323, 25)])
        d.line([(16, 157), (100, 157), (100, 139), (190, 139), (190, 110), (275, 110), (275, 78), (326, 78)], R, 2)
        d.line([(16, 140), (326, 140)], B, 1, True)
        d.t(320, 153, "Entry / breakeven", B, "end", 10)
        d.t(20, 172, "Stop loss hanya bergerak searah keuntungan", R, "start", 10)
    return d


def recipe_diagram(rec):
    """Ubah diagram sederhana dari Playbook menjadi SVG bertema."""
    src = rec["d"]
    d = D()
    h = src.get("h", 196)
    d.parts = []

    def col(c):
        return {"bull": G, "accent": G, "accentDeep": G, "bear": R, "gold": Y,
                "blue": B, "purple": P, "sub": M, "ink": "var(--text)"}.get(c, B)

    for z in src.get("z", []):
        x, y, w, hh = z["r"]
        d.rect(x, y, w, hh, col(z.get("c")), .18)
        if z.get("label"):
            d.t(z.get("lx", x), z.get("ly", y - 3), z["label"], col(z.get("c")), "start", 9)
    for v in src.get("vp", []):
        if isinstance(v, list) and len(v) >= 4:
            # Simpan bentuk bar profil volume secara sederhana di sisi kanan.
            d.rect(v[0], v[1], v[2], v[3], B, .25)
    for cu in src.get("curves", []):
        pts = cu.get("pts", [])
        if pts:
            d.line(pts, col(cu.get("c")), 1.6, bool(cu.get("dash")))
    for ln in src.get("l", []):
        a = ln.get("a")
        if isinstance(a, list) and len(a) == 4:
            d.line([(a[0], a[1]), (a[2], a[3])], col(ln.get("c")), 1.3, True)
    for k in src.get("k", []):
        x, o, c, hi, lo, w = k
        d.candle(x, o, c, hi, lo, w)
    if src.get("p"):
        d.line(src["p"], B, 2.5)
    for arrow in src.get("a", []):
        x1, y1, x2, y2 = arrow["a"]
        c = col(arrow.get("c"))
        angle = math.atan2(y2-y1, x2-x1)
        d.line([(x1,y1),(x2,y2)], c, 1.8)
        p1 = (x2-6*math.cos(angle-.5), y2-6*math.sin(angle-.5))
        p2 = (x2-6*math.cos(angle+.5), y2-6*math.sin(angle+.5))
        d.line([p1,(x2,y2),p2], c, 1.8)
    for dot in src.get("dots", []):
        d.dot(dot["x"], dot["y"], col(dot.get("c")))
    for t in src.get("t", []):
        d.t(t["x"], t["y"], t.get("s", ""), col(t.get("c")), t.get("a", "middle"), 10)
    s = d.svg(rec["title"])
    return s.replace("0 0 340 176", f"0 0 340 {h}")


CORE = [
("ema", "EMA Cross 20/50/200", "Tren", "dashboard/ema.html",
 "EMA 20 cepat mengikuti harga, EMA 50 menunjukkan tren menengah, dan EMA 200 menjadi acuan tren panjang. Susunan harga > EMA 20 > EMA 50 > EMA 200 menandakan tren naik yang kuat.",
 "Gunakan untuk menentukan arah tren. Golden Cross terjadi saat EMA 50 memotong EMA 200 ke atas; Death Cross adalah kebalikannya.",
 "Di pasar sideways, EMA sering bersilangan tanpa menghasilkan tren. Semua EMA bersifat lagging."),
("ema21", "21 EMA & Loss of 21 EMA", "Tren", "dashboard/ema21.html",
 "EMA 21 berfungsi sebagai support atau resistance dinamis. Reclaim berarti harga kembali ditutup di atas EMA 21, sedangkan Loss of 21 EMA terjadi saat harga ditutup di bawahnya.",
 "Pantau apakah pullback tertahan di EMA 21. Bandingkan posisi harian dengan EMA 21 mingguan sebelum menyimpulkan.",
 "Satu sumbu candle yang menembus EMA belum tentu penembusan valid. Tunggu penutupan candle."),
("rsi", "RSI 14", "Momentum", "dashboard/rsi.html",
 "Relative Strength Index mengukur momentum pada skala 0–100. Nilai di atas 70 dianggap overbought, di bawah 30 oversold, dan garis 50 memisahkan momentum kuat dari lemah.",
 "Cari divergensi: harga membuat puncak lebih tinggi sementara RSI membuat puncak lebih rendah, atau sebaliknya. Tunggu konfirmasi harga.",
 "Dalam tren kuat, RSI bisa bertahan lama di area overbought atau oversold. Jangan langsung melawan tren."),
("macd", "MACD", "Momentum", "dashboard/macd.html",
 "MACD adalah selisih EMA 12 dan EMA 26. Garis Signal adalah EMA 9 dari MACD, sedangkan histogram menunjukkan jarak antara keduanya.",
 "Persilangan MACD ke atas Signal bernuansa bullish; ke bawah bernuansa bearish. Posisi terhadap garis nol membantu membaca arah momentum.",
 "Persilangan bisa terlambat setelah sebagian besar pergerakan terjadi. Konfirmasi dengan struktur harga."),
("macdw", "HTF MACD Mingguan", "Momentum", "dashboard/macdw.html",
 "MACD 12/26/9 pada timeframe mingguan menyaring kebisingan harian dan menunjukkan momentum jangka menengah hingga panjang.",
 "Utamakan sinyal harian yang searah dengan MACD mingguan. Periksa apakah cross masih aktif pada penutupan minggu.",
 "Sinyal pada candle mingguan yang belum ditutup dapat berubah sebelum akhir minggu."),
("bb", "Bollinger Bands", "Volatilitas", "dashboard/bb.html",
 "Bollinger Bands 20, 2 terdiri dari SMA 20 dan dua pita selebar dua standar deviasi. Pita menyempit saat volatilitas rendah dan melebar saat volatilitas meningkat.",
 "Saat squeeze, bersiaplah menghadapi ekspansi. Tentukan arah breakout dari penutupan harga, volume, dan pita tengah.",
 "Squeeze tidak memberi tahu arah breakout. Harga dapat terus berjalan di sepanjang pita atas saat tren kuat."),
("stoch", "Stochastic & ADX / DI Cross", "Momentum", "dashboard/stoch.html",
 "Stochastic %K dan %D membandingkan harga penutupan dengan rentang harga terbaru. ADX mengukur kekuatan tren, sedangkan +DI dan −DI menunjukkan arahnya.",
 "Dalam pasar ranging, perhatikan persilangan Stochastic di bawah 20 atau di atas 80. Gunakan ADX untuk menilai apakah pasar sedang trending.",
 "Stochastic sering memberi sinyal palsu saat tren kuat. ADX tinggi menunjukkan tren kuat, bukan arah naiknya."),
("fib", "Fibonacci Retracement", "Level", "dashboard/fib.html",
 "Fibonacci membagi jarak antara swing high dan swing low menjadi level koreksi 0,236; 0,382; 0,5; 0,618; dan 0,786. Area 0,618–0,65 sering disebut Golden Pocket.",
 "Gunakan setelah impuls yang jelas untuk mencari area pullback. Kombinasikan dengan support, resistance, atau EMA.",
 "Memilih swing yang berbeda menghasilkan level berbeda. Sentuhan pertama ke level Fibonacci belum menjamin pembalikan."),
("fibjt", "Struktur Pola & Fibonacci JT", "Struktur", "dashboard/fibjt.html",
 "Dashboard ini menggabungkan retracement 0,236–0,786 dan ekstensi 1,272 / 1,618 dengan struktur seperti double top, breakdown, dan pantulan support.",
 "Tunggu harga menembus neckline double top atau memantul dari support. Ekstensi dapat dipakai sebagai acuan target.",
 "Dua puncak belum membentuk reversal sebelum neckline ditembus. Perhatikan juga false breakdown."),
("ichimoku", "Ichimoku Cloud", "Tren", "dashboard/ichimoku.html",
 "Ichimoku menggabungkan Tenkan, Kijun, Chikou, serta awan Kumo dari Senkou A dan Senkou B untuk membaca tren dan area support/resistance.",
 "Skenario bullish menguat jika harga menembus ke atas Kumo, Tenkan di atas Kijun, dan awan di depan berwarna hijau.",
 "Di dalam awan, arah pasar sering tidak jelas. Kumo yang tebal dapat menjadi hambatan lebih kuat."),
("dijt", "DI Cross JT", "Tren", "dashboard/dijt.html",
 "DI Cross JT membandingkan +DI dan −DI bersama ADX 14. +DI di atas −DI menunjukkan dominasi pembeli, sedangkan −DI yang lebih tinggi menunjukkan dominasi penjual.",
 "Persilangan DI lebih meyakinkan bila ADX naik dan mencapai 25 atau lebih, yang menandakan tren kuat.",
 "ADX yang tinggi tetapi menurun dapat berarti tren masih kuat namun mulai kehilangan tenaga."),
("sr", "Support & Resistance", "Level", "dashboard/fibjt.html",
 "Support adalah area tempat tekanan beli cenderung menahan penurunan. Resistance adalah area tempat tekanan jual cenderung membatasi kenaikan.",
 "Tandai zona dari beberapa puncak dan lembah sebelumnya. Jika resistance ditembus lalu retest bertahan, zona itu dapat berubah menjadi support.",
 "Anggap support dan resistance sebagai zona, bukan garis harga yang eksak. Waspadai breakout palsu."),
("candle", "Pola Candlestick Reversal", "Struktur", "chart/idx.html",
 "Hammer memiliki badan kecil dan sumbu bawah panjang. Bullish engulfing adalah candle naik yang badannya menelan badan candle turun sebelumnya; kebalikannya adalah bearish engulfing.",
 "Cari pola di support atau resistance setelah pergerakan panjang, lalu tunggu konfirmasi candle berikutnya.",
 "Pola yang muncul di tengah rentang tanpa level penting biasanya kurang berarti."),
("risk", "Manajemen Risiko & Position Sizing", "Risiko", "backtester.html",
 "Ukuran posisi = (modal × persentase risiko) ÷ jarak antara harga entry dan stop loss. Contoh: modal Rp10.000.000, risiko 1%, entry Rp1.000, stop Rp950 → 2.000 unit.",
 "Tentukan titik invalidasi sebelum masuk. Batasi risiko sekitar 0,5–1% per transaksi untuk pemula dan cari rasio imbalan terhadap risiko minimal 1:2.",
 "Menggeser stop loss menjauh untuk memberi ruang akan memperbesar kerugian. Perhitungkan biaya transaksi, spread, dan gap."),
("mtf", "Multi-Timeframe Analysis", "Struktur", "kesimpulan-idx.html",
 "Analisis dari timeframe besar ke kecil: mingguan untuk arah utama, harian untuk menemukan setup, dan 4 jam untuk menentukan waktu masuk.",
 "Prioritaskan setup ketika beberapa timeframe searah. Playbook konfluensi menyarankan minimal tiga lapisan konfluensi yang berimpit di area yang sama.",
 "Sinyal kecil yang berlawanan dengan tren besar lebih mudah gagal. Jangan terus mengganti timeframe hanya untuk membenarkan posisi."),
("macro", "Rotasi Sektor & Makro", "Makro", "makro.html",
 "Rotasi sektor terjadi ketika dana berpindah antarbidang usaha. Suku bunga, inflasi, DXY, dan imbal hasil obligasi memengaruhi selera risiko pasar.",
 "Bandingkan kekuatan relatif sektor pada periode mingguan dan bulanan. Perhatikan kalender FOMC, CPI, NFP, dan BI Rate.",
 "Pemimpin periode lalu belum tentu tetap unggul. Hindari menganggap pola rotasi historis selalu berulang."),
]

RECIPE_SHORT = [
 "Konfluensi Makro 7th Key",
 "SMC/ICT + Orderflow Sniper",
 "Wyckoff Spring/UTAD",
 "Harmonic PRZ + Divergensi",
 "Breakout Momentum VCP",
 "Al Brooks Trend Continuation",
 "Pembalikan setelah Likuidasi Kripto",
 "Ichimoku + Market Profile",
]
RECIPE_LINKS = [
 "dashboard/fibjt.html", "chart/crypto.html", "chart/us.html", "dashboard/rsi.html",
 "screener.html", "dashboard/ema21.html", "chart/crypto.html", "dashboard/ichimoku.html",
]


def shorten(s, limit=190):
    if len(s) <= limit:
        return s
    cut = s[:limit]
    # Utamakan batas kalimat.
    pos = max(cut.rfind(". "), cut.rfind("; "))
    if pos > limit * .45:
        return cut[:pos] + "."
    return cut.rsplit(" ", 1)[0].rstrip(",;:") + "…"


def build_guides(base, dashboards, makro):
    source = json.loads((Path(__file__).resolve().parent / "data" / "perpustakaan.json").read_text(encoding="utf-8"))
    enc = {x["id"]: x for x in source["INDEX"]}
    playbook = source["playbook"]
    encyclopedia = source["encyclopedia"]

    def ref(label, url):
        return {"label": label, "url": url}

    play_ref = ref("Playbook Konfluensi & Manajemen Risiko", playbook)
    enc_ref = ref("Ensiklopedia Pola Trading Lengkap", encyclopedia)

    def entry_ref(key):
        x = enc[key]
        return ref(x["name"], urljoin(encyclopedia, x["href"]))

    cards = []
    for key, title, cat, link, desc, when, trap in CORE:
        c = {"id": "g-" + key, "type": "guide", "title": title, "cat": cat,
             "desc": desc, "when": when, "trap": trap,
             "url": base + link, "svg": diagram(key).svg(title), "sections": [], "refs": []}
        if key in dashboards and "BTC-USD" in dashboards[key]:
            e = dashboards[key]["BTC-USD"]
            v = e.get("V", {}).get(key)
            if v:
                c["sections"].append({"title": "Contoh Bitcoin · " + e["dates"][-1], "items": [v["note"]]})
        cards.append(c)
    by = {c["id"][2:]: c for c in cards}

    for key, ids in {
        "candle": ["cs-hammer", "cs-bull-engulf", "cs-bear-engulf", "cs-morning"],
        "fibjt": ["cp-double-top", "cp-double-bottom"],
        "sr": ["cp-asc-tri"],
    }.items():
        by[key]["sections"].append({"title": "Dari Ensiklopedia Pola Trading",
                                    "items": [enc[i]["name"] + ": " + enc[i]["sum"] for i in ids]})
        by[key]["refs"] += [entry_ref(i) for i in ids[:2]]
    by["risk"]["sections"].append({"title": source["RULES"][0]["title"], "items": source["RULES"][0]["items"]})
    by["risk"]["refs"].append(play_ref)
    by["mtf"]["sections"].append({"title": "Checklist sebelum entry",
                                  "items": [x["t"] + " — " + x["d"] for x in source["CHECKS"]]})
    by["mtf"]["refs"].append(play_ref)
    by["fib"]["refs"].append(enc_ref)

    def pct(v):
        return "—" if v is None else (("+" if v > 0 else "") + f"{v:.2f}".replace(".", ",") + "%")

    us = [x for x in makro.get("us", []) if x.get("m1") is not None]
    if us:
        us = sorted(us, key=lambda x: x["m1"], reverse=True)
        by["macro"]["sections"].append({
            "title": "Sektor US · perubahan 1 bulan",
            "items": [f"{x['name']} ({x['sym']}): {pct(x['m1'])} · {x['date']}" for x in us]})
    idx = [x for x in makro.get("idx", []) if x.get("m1") is not None]
    if idx:
        by["macro"]["sections"].append({
            "title": "Sektor IDX · perubahan 1 bulan",
            "items": [f"{x['name']}: {pct(x['m1'])}" for x in idx]})
    by["macro"]["refs"].append(ref("Kesimpulan & Outlook Makro", base + "outlook-makro.html"))

    def add(key, title, cat, desc, when, trap, link, sections, refs, svg=None):
        cards.append({"id": "g-" + key, "type": "guide", "title": title, "cat": cat,
                      "desc": desc, "when": when, "trap": trap, "url": base + link,
                      "svg": svg or diagram(key).svg(title),
                      "sections": sections, "refs": refs})

    add("elliott", "Elliott Wave: Impuls & Koreksi", "Pola",
        "Gelombang impuls terdiri dari lima gelombang searah tren utama, lalu diikuti koreksi tiga gelombang A–B–C.",
        "Gunakan di timeframe mingguan atau harian untuk menilai posisi harga dalam siklus tren.",
        "Hitungan gelombang bisa berbeda antaranalis. Siapkan skenario cadangan jika aturan utama dilanggar.",
        "dashboard/fib.html",
        [{"title": "Pedoman Elliott Wave", "items": [f"{a}: {b}" for a, b in source["EW"]]}],
        [enc_ref, entry_ref("ew-impulse")])

    add("harmonic", "Pola Harmonic & Zona PRZ", "Pola",
        "Pola harmonik seperti Gartley, Bat, Butterfly, dan Crab menggunakan rasio Fibonacci untuk memperkirakan Potential Reversal Zone (PRZ) di titik D.",
        "Cocokkan rasio setiap kaki pola, lalu tunggu divergensi atau candlestick pembalikan di PRZ.",
        "Jangan masuk hanya karena harga menyentuh PRZ. Rasio yang melenceng jauh membatalkan pola.",
        "dashboard/fib.html",
        [{"title": "Rasio pola · B / C / D", "items": [f"{r[0]}: B {r[1]} · C {r[2]} · D {r[3]}" for r in source["HARM"]]}],
        [enc_ref, play_ref])

    add("hs", "Head & Shoulders", "Pola",
        "Pola tiga puncak dengan kepala di tengah lebih tinggi daripada dua bahu. Kebalikannya, inverse head & shoulders, muncul setelah tren turun.",
        "Konfirmasi bearish terjadi saat harga ditutup di bawah neckline. Proyeksikan jarak kepala ke neckline untuk memperkirakan target.",
        "Jangan menganggap pola selesai sebelum neckline ditembus; harga masih bisa melanjutkan tren sebelumnya.",
        "dashboard/fibjt.html",
        [{"title": "Variasi pola", "items": [enc[i]["name"] + ": " + enc[i]["sum"] for i in ["cp-hst", "cp-hsb"]]}],
        [enc_ref, entry_ref("cp-hst")])

    add("triangle", "Ascending Triangle", "Pola",
        enc["cp-asc-tri"]["sum"] + " Dasar yang makin tinggi menunjukkan tekanan beli meningkat sementara harga tertahan di resistance.",
        "Tunggu penutupan di atas resistance yang didukung volume meningkat, atau tunggu retest yang bertahan.",
        "Segitiga juga dapat ditembus ke bawah. Tentukan stop loss sebelum breakout terjadi.",
        "screener.html",
        [{"title": "Pola terkait", "items": [enc[i]["name"] + ": " + enc[i]["sum"] for i in ["cp-desc-tri", "cp-sym-tri", "cp-cup"]]}],
        [enc_ref, entry_ref("cp-asc-tri")])

    for i, r in enumerate(source["RECIPES"]):
        sections = [
            {"title": "Penjelasan", "items": [r["idea"]]},
            {"title": "Lapisan konfluensi", "items": r["layers"]},
            {"title": "Entry", "items": [r["entry"]]},
            {"title": "Stop loss", "items": [r["sl"]]},
            {"title": "Target", "items": [r["tp"]]},
            {"title": "Kondisi pasar", "items": [r["market"]]},
            {"title": "Kapan dilewati", "items": [r["skip"]]},
        ]
        refs = [play_ref] + [ref(x["label"], urljoin(playbook, x["href"])) for x in r.get("links", [])]
        add("r" + str(i + 1), RECIPE_SHORT[i], "Konfluensi", shorten(r["idea"]),
            shorten(r["entry"], 150), shorten(r["skip"], 150), RECIPE_LINKS[i],
            sections, refs, recipe_diagram(r))

    add("checklist", "Checklist Konfluensi Sebelum Entry", "Risiko",
        "Sebelum membuka posisi, pastikan arah timeframe besar, lokasi harga, dan pemicu entry saling mendukung.",
        "Gunakan kedelapan pemeriksaan di Detail untuk setiap transaksi. Cari minimal tiga lapisan konfluensi.",
        "Sekadar menyentuh zona kunci belum merupakan pemicu entry. Hindari entry saat berita berdampak tinggi.",
        "screener.html",
        [{"title": "Checklist", "items": [x["t"] + " — " + x["d"] for x in source["CHECKS"]]}],
        [play_ref])

    add("trailing", "Trailing Stop & Ambil Profit Bertahap", "Risiko",
        "Setelah harga bergerak menguntungkan, amankan sebagian profit dan geser stop loss mengikuti struktur, ATR, atau EMA 21.",
        "Contoh pembagian: 50% di TP1, 30% di TP2, dan 20% sisanya mengikuti tren. Pertimbangkan breakeven setelah TP1.",
        "Jangan pernah menjauhkan stop loss dari harga hanya untuk memberi ruang tambahan.",
        "dashboard/ema21.html",
        [{"title": r["title"], "items": r["items"]} for r in source["RULES"][1:]],
        [play_ref])
    return cards
