#!/usr/bin/env python3
"""news-image-20261204: sum up Friday 4 December 2026's world news.

One-page newspaper, 1024x1024 PNG, pure Python stdlib only (zlib,
struct, math, os). No network, no randomness, no timestamps: two runs
produce byte-identical output.

Layout (after the 22 Nov top-1 pattern, tightened 3 Dec): masthead,
headline ticker, big-number stats strip, a FRIDAY HOUR BY HOUR
timeline (the twist: the day told as a clock), 13 numbered stories
each with its own flat code-drawn illustration, world map with
numbered pins, briefs, DATE CHECK box, sources footer.

Font revised 4 Dec (rev2, at Bos's request "lebih tebal + rapi"):
glyphs widened (XWIDE 1.22), strokes thickened (t=size/6, min 2
for size>=9), m/r/u/e/6/%/euro redrawn; sizes rebalanced so the
wider text still fits the cards.

All 13 main stories happened, or were first reported, on Friday
4 December 2026, verified against Reuters/AP/BBC/Al Jazeera/
Guardian/KCNA/UN/NHS/FIDE/BOM/ACCC and the 4 Dec news roundups:
 1 Kyiv holds a day of mourning (4 Dec, mayor's decree)
 2 Kim returns home after China state visit (4 Dec, KCNA)
 3 First 500 troops for Gaza force (announced overnight, Reuters)
 4 Gaza floods hit 2,800 shelters; boy, 5, drowned (UN, 4 Dec)
 5 Italy general strike halts rail and transit (4 Dec)
 6 US Nov jobs report due 13:30 UTC (4 Dec, BLS)
 7 Bolton faces sentencing today, Greenbelt (4 Dec)
 8 Iran claims new tanker mine hit in Hormuz (claim, 4 Dec)
 9 Woolworths 'Prices Dropped' ruled misleading (court, 4 Dec)
10 Summer extremes to cost EU 112bn euro (study, reported 4 Dec)
11 England flu: record 3,834 beds a day (NHS, reported 4 Dec)
12 Sydney bakes at 41C in extreme heatwave (4 Dec, BOM)
13 Gukesh trails 3-5 into Game 9, Geneva (4 Dec, FIDE)
Briefs 14-29: Darfur drone strike, Gonzalez returns, Trump
permitting law, Seoul shares, Korea fines, Monash IVF, NZ CPTPP,
Bangladesh Ganga, UNESCO relic row, UNDP report, shadow ships,
NASA rover wheel, Japan-Colombia U-17, COSAFA, kaitiakitanga,
Bitcoin near $55K.
DATE CHECK excludes earlier news: Buffett died 1 Dec, Huang
hearing 3 Dec, Kim Keon Hee sentenced 3 Dec, Nobel chair ousted
2 Dec, Bitcoin crash 3 Dec, Turkey quake 3 Dec, India bills
3 Dec, Kyiv mall strike 3 Dec (the mourning day is 4 Dec).
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (248, 244, 233)
INK = (28, 28, 28)
TEAL = (14, 59, 50)
GOLD = (201, 162, 39)
LGOLD = (242, 217, 140)
RED = (179, 38, 30)
DARKRED = (122, 20, 16)
GREY = (110, 106, 94)
LGREY = (221, 213, 192)
WHITE = (255, 255, 255)
BLACK = (16, 16, 16)
CREAM = (239, 233, 214)
GREEN = (46, 107, 52)
SKY = (220, 233, 245)
MAPSEA = (203, 223, 232)
MAPLAND = (233, 214, 170)
NAVY = (43, 58, 85)
SLATE = (91, 107, 140)
LSLATE = (122, 138, 168)
SUN = (232, 160, 32)
BROWN = (91, 74, 47)
OLIVE = (91, 107, 58)
DOLIVE = (63, 91, 42)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, int(x))
        y0 = max(0, int(y))
        x1 = min(self.w, int(x + w))
        y1 = min(self.h, int(y + h))
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        stride = self.w * 3
        for yy in range(y0, y1):
            base = yy * stride + x0 * 3
            self.px[base:base + (x1 - x0) * 3] = row

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for s in range(steps + 1):
            x = x0 + dx * s // steps
            y = y0 + dy * s // steps
            self.fill_rect(x - t // 2, y - t // 2, t, t, c)

    def seg(self, x0, y0, x1, y1, c, t=1):
        """Thick segment (a t x t square at each step point)."""
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        off = t // 2
        for s in range(steps + 1):
            x = x0 + dx * s // steps
            y = y0 + dy * s // steps
            self.fill_rect(x - off, y - off, t, t, c)

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.fill_rect(cx - dx, cy + dy, dx * 2 + 1, 1, c)

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.fill_rect(cx - dx, cy + dy, dx * 2 + 1, 1, c)

    def ring(self, cx, cy, r, c, t=1):
        for a in range(360):
            rad = math.radians(a)
            self.fill_rect(int(cx + r * math.cos(rad)) - t // 2,
                           int(cy + r * math.sin(rad)) - t // 2, t, t, c)

    def poly(self, pts, c):
        """Fill a polygon (scanline)."""
        if len(pts) < 3:
            return
        pts = [(int(px), int(py)) for px, py in pts]
        ys = [p[1] for p in pts]
        y0, y1 = max(0, min(ys)), min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x0, yy0 = pts[i]
                x1, yy1 = pts[(i + 1) % n]
                if yy0 == yy1:
                    continue
                if (y >= min(yy0, yy1)) and (y < max(yy0, yy1)):
                    xs.append(x0 + (y - yy0) * (x1 - x0) / (yy1 - yy0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[k]), y, int(xs[k + 1]) - int(xs[k]) + 1, 1, c)

    def tri(self, x0, y0, x1, y1, x2, y2, c):
        self.poly([(x0, y0), (x1, y1), (x2, y2)], c)


def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))

# ---------------------------------------------------------------- vector font
# Own stroke font. Grid: x 0..6, y 0..14. Capitals y 0..11, baseline
# y=11, lowercase x-height y 4..11, descenders to y=14. Each glyph is
# strokes separated by ";", each stroke a polyline of "x,y" points.
FONT = {
    "A": "0,11 3,0 6,11;2,7 4,7",
    "B": "0,0 0,11;0,0 4,0 6,1 6,3 4,5 0,5;0,5 4,5 6,6 6,9 4,11 0,11",
    "C": "6,2 5,0 2,0 0,2 0,9 2,11 5,11 6,9",
    "D": "0,0 0,11;0,0 4,0 6,2 6,9 4,11 0,11",
    "E": "0,0 0,11;0,0 6,0;0,5 5,5;0,11 6,11",
    "F": "0,0 0,11;0,0 6,0;0,5 5,5",
    "G": "6,2 5,0 2,0 0,2 0,9 2,11 5,11 6,9 6,6;6,6 3,6",
    "H": "0,0 0,11;6,0 6,11;0,5 6,5",
    "I": "3,0 3,11;1,0 5,0;1,11 5,11",
    "J": "6,0 6,8 5,11 2,11 1,9",
    "K": "0,0 0,11;6,0 0,5;1,4 6,11",
    "L": "0,0 0,11;0,11 6,11",
    "M": "0,11 0,0 3,6 6,0 6,11",
    "N": "0,11 0,0 6,11 6,0",
    "O": "2,0 5,0 6,2 6,9 5,11 2,11 0,9 0,2 2,0",
    "P": "0,0 0,11;0,0 4,0 6,1 6,4 4,5 0,5",
    "Q": "2,0 5,0 6,2 6,9 5,11 2,11 0,9 0,2 2,0;4,8 6,11",
    "R": "0,0 0,11;0,0 4,0 6,1 6,4 4,5 0,5;4,5 6,11",
    "S": "5,1 4,0 2,0 1,1 0,3 1,5 5,6 6,8 6,10 5,11 3,11 1,10",
    "T": "0,0 6,0;3,0 3,11",
    "U": "0,0 0,8 1,11 5,11 6,8 6,0",
    "V": "0,0 3,11 6,0",
    "W": "0,0 1,11 3,4 5,11 6,0",
    "X": "0,0 6,11;6,0 0,11",
    "Y": "0,0 3,5 6,0;3,5 3,11",
    "Z": "0,0 6,0 0,11 6,11",
    "a": "1,5 5,5 6,6 6,9 5,11 1,11 0,10 0,7 1,5;6,4 6,11",
    "b": "0,0 0,11;0,7 1,5 5,5 6,6 6,9 5,11 1,11 0,10",
    "c": "6,6 5,4 2,4 0,6 0,9 2,11 5,11 6,9",
    "d": "6,0 6,11;6,7 5,5 1,5 0,6 0,9 1,11 5,11 6,10",
    "e": "6,9 6,7 5,5 2,5 0,7 0,9 2,11 5,11 6,10;0,8 6,8",
    "f": "4,0 2,0 1,2 1,11;0,5 4,5",
    "g": "6,5 5,4 1,4 0,5 0,9 1,11 5,11 6,10 6,7;6,11 6,13 5,14 2,14 1,12",
    "h": "0,0 0,11;0,7 1,5 5,5 6,6 6,11",
    "i": "3,4 3,11;3,0 3,2",
    "j": "4,4 4,12 3,14 1,14;4,0 4,2",
    "k": "0,0 0,11;5,4 0,7;1,6 5,11",
    "l": "2,0 2,11",
    "m": "0,11 0,5 1,4 2,4 3,5 3,11;3,5 4,4 5,4 6,6 6,11",
    "n": "0,11 0,5 1,4 5,4 6,5 6,11",
    "o": "1,5 5,5 6,6 6,9 5,11 1,11 0,10 0,7 1,5",
    "p": "0,4 0,14;0,7 1,5 5,5 6,6 6,9 5,11 1,11 0,10",
    "q": "6,4 6,14;6,7 5,5 1,5 0,6 0,9 1,11 5,11 6,10",
    "r": "0,11 0,4;0,7 1,4 5,4 6,6",
    "s": "5,5 4,4 2,4 1,5 0,7 1,8 5,8 6,9 6,10 5,11 3,11 1,10",
    "t": "3,0 3,11;1,6 5,6;3,11 5,11",
    "u": "0,4 0,9 2,11 4,11 6,9 6,4",
    "v": "0,4 3,11 6,4",
    "w": "0,4 1,11 3,5 5,11 6,4",
    "x": "0,4 6,11;6,4 0,11",
    "y": "0,4 3,11 6,4;3,11 3,13 2,14",
    "z": "0,4 6,4 0,11 6,11",
    "0": "2,0 5,0 6,2 6,9 5,11 2,11 0,9 0,2 2,0",
    "1": "3,0 3,11;2,2 3,0;1,11 5,11",
    "2": "1,2 2,0 4,0 6,2 6,4 4,6 0,11 6,11",
    "3": "1,1 2,0 4,0 6,2 6,3 4,5 3,5;3,5 5,5 6,6 6,9 5,11 3,11 1,10",
    "4": "4,0 4,11;0,7 6,7;0,7 4,0",
    "5": "6,0 0,0 0,5 4,5 6,6 6,9 5,11 2,11 0,10",
    "6": "6,2 5,0 2,0 1,2 0,5 0,8 1,11 5,11 6,9 6,7 5,5 2,5 1,6",
    "7": "0,0 6,0 3,11",
    "8": "2,0 5,0 6,1 6,3 5,5 2,5 1,3 1,1 2,0;2,5 5,5 6,7 6,9 5,11 2,11 1,9 1,7 2,5",
    "9": "2,1 4,0 6,2 6,5 5,7 2,7 1,5 1,3 2,1;6,5 6,10 5,11 3,11",
    ".": "3,10 3,11",
    ",": "3,10 3,12 2,14",
    ":": "3,3 3,4;3,9 3,10",
    ";": "3,3 3,4;3,9 3,12 2,14",
    "'": "4,0 3,2",
    '"': "2,0 2,2;4,0 4,2",
    "-": "1,7 5,7",
    "\u2013": "0,7 6,7",
    "\u2014": "0,7 6,7",
    "(": "4,0 2,3 2,8 4,11",
    ")": "2,0 4,3 4,8 2,11",
    "/": "5,0 1,11",
    "%": "5,0 1,11;1,0 3,0 3,2 1,2;4,9 6,9 6,11 4,11",
    "$": "3,0 3,11;5,2 4,0 2,0 1,1 0,3 1,5 5,6 6,8 6,10 5,11 3,11 1,10",
    "\u20ac": "6,2 5,0 2,0 0,2 0,9 2,11 5,11 6,9;0,4 6,4;0,7 6,7",
    "\u00b0": "2,0 4,0 4,2 2,2 2,0",
    "+": "3,4 3,10;0,7 6,7",
    "!": "3,0 3,8;3,10 3,11",
    "?": "2,1 3,0 5,0 6,2 6,3 4,5 3,6 3,7;3,10 3,11",
    "\u00b7": "2,7 2,8",
    " ": "",
}
NARROW = set("il1.,:;'\"!°·")
ADV = {"f": 5, "t": 6, " ": 4}


def _glyph(ch):
    s = FONT.get(ch)
    if s is None:
        return []
    strokes = []
    for part in s.split(";"):
        pts = []
        for tok in part.split():
            a, b = tok.split(",")
            pts.append((int(a), int(b)))
        if len(pts) >= 2:
            strokes.append(pts)
        elif len(pts) == 1:
            strokes.append([pts[0], pts[0]])
    return strokes


def _adv(ch):
    if ch in ADV:
        return ADV[ch]
    if ch in NARROW:
        return 4
    return 7


XWIDE = 1.22  # horizontal stretch: the old 6-wide grid read tall-thin


def text_width(s, size):
    sc = size / 11.0 * XWIDE
    return sum(_adv(ch) * sc for ch in s)


def draw_text(cv, x, y, s, size, color, align="left"):
    """Draw text; y is the TOP of the cap height. Returns width drawn."""
    sc = size / 11.0
    xsc = sc * XWIDE
    t = 1 if size <= 8 else max(2, int(round(size / 6.0)))
    w = text_width(s, size)
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    cx = x
    for ch in s:
        for stroke in _glyph(ch):
            for i in range(len(stroke) - 1):
                x0, y0 = stroke[i]
                x1, y1 = stroke[i + 1]
                cv.seg(int(round(cx + x0 * xsc)), int(round(y + y0 * sc)),
                       int(round(cx + x1 * xsc)), int(round(y + y1 * sc)),
                       color, t)
        cx += _adv(ch) * xsc
    return w


def wrap(s, size, maxw):
    """Greedy word wrap; returns list of lines fitting maxw."""
    words = s.split(" ")
    lines = []
    cur = ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if text_width(trial, size) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, s, size, color, maxw, leading):
    """Draw wrapped paragraph; returns y after the last line."""
    for line in wrap(s, size, maxw):
        draw_text(cv, x, y, line, size, color)
        y += leading
    return y

# ---------------------------------------------------------------- illustrations
class Ill:
    """Scaled drawing helper inside an illustration rect."""

    def __init__(self, cv, x, y, w, h, bw, bh):
        self.cv = cv
        self.x = x
        self.y = y
        self.sx = w / bw
        self.sy = h / bh

    def X(self, v):
        return self.x + v * self.sx

    def Y(self, v):
        return self.y + v * self.sy

    def rect(self, x0, y0, w0, h0, c):
        self.cv.fill_rect(self.X(x0), self.Y(y0),
                          max(1, w0 * self.sx), max(1, h0 * self.sy), c)

    def circ(self, cx, cy, r, c):
        self.cv.circle(int(self.X(cx)), int(self.Y(cy)),
                       max(1, int(r * self.sx)), c)

    def tri(self, x0, y0, x1, y1, x2, y2, c):
        self.cv.tri(self.X(x0), self.Y(y0), self.X(x1), self.Y(y1),
                    self.X(x2), self.Y(y2), c)

    def line(self, x0, y0, x1, y1, c, t=1):
        self.cv.line(int(self.X(x0)), int(self.Y(y0)),
                     int(self.X(x1)), int(self.Y(y1)), c, t)

    def poly(self, pts, c):
        self.cv.poly([(self.X(px), self.Y(py)) for px, py in pts], c)

    def text(self, x, y, s, size, color, align="left"):
        draw_text(self.cv, self.X(x), self.Y(y), s, int(size * self.sy),
                  color, align)


def ill_kyiv(cv, x, y, w, h):
    p = Ill(cv, x, y, w, h, 300, 58)
    p.rect(0, 0, 300, 58, NAVY)
    p.rect(20, 22, 34, 36, SLATE)
    p.rect(60, 14, 30, 44, LSLATE)
    p.rect(96, 26, 26, 32, SLATE)
    p.rect(200, 20, 40, 38, SLATE)
    p.rect(250, 28, 30, 30, LSLATE)
    p.rect(150, 10, 8, 48, GOLD)
    p.rect(158, 18, 26, 10, GOLD)
    p.circ(270, 12, 7, LGOLD)
    p.rect(60, 20, 6, 6, LGOLD)
    p.rect(72, 20, 6, 6, LGOLD)
    p.rect(60, 32, 6, 6, LGOLD)
    p.rect(20, 30, 6, 6, LGOLD)
    p.rect(210, 26, 6, 6, LGOLD)
    p.rect(222, 26, 6, 6, LGOLD)


def ill_kim(cv, x, y, w, h):
    p = Ill(cv, x, y, w, h, 300, 58)
    p.rect(0, 0, 300, 58, SKY)
    p.rect(0, 40, 300, 18, OLIVE)
    p.rect(30, 26, 240, 14, RED)
    p.rect(36, 29, 14, 8, WHITE)
    p.rect(56, 29, 14, 8, WHITE)
    p.rect(76, 29, 14, 8, WHITE)
    p.circ(270, 12, 9, LGOLD)
    p.rect(120, 44, 60, 4, BROWN)
    p.rect(130, 48, 6, 6, BLACK)
    p.rect(160, 48, 6, 6, BLACK)


def ill_gaza_force(cv, x, y, w, h):
    p = Ill(cv, x, y, w, h, 300, 58)
    p.rect(0, 0, 300, 58, (232, 220, 192))
    p.rect(20, 30, 60, 16, OLIVE)
    p.circ(35, 26, 8, DOLIVE)
    p.circ(60, 26, 8, DOLIVE)
    p.rect(110, 28, 70, 18, (107, 123, 74))
    p.circ(125, 24, 8, DOLIVE)
    p.circ(155, 24, 8, DOLIVE)
    p.rect(210, 14, 50, 30, WHITE)
    cv.rect(int(p.X(210)), int(p.Y(14)), int(50 * p.sx), int(30 * p.sy),
           TEAL, 2)
    p.text(235, 20, "500", 16, TEAL, "center")
    p.circ(272, 12, 8, GOLD)


def ill_gaza_floods(cv, x, y, w, h):
    p = Ill(cv, x, y, w, h, 180, 44)
    p.rect(0, 0, 180, 44, (157, 184, 201))
    p.tri(40, 34, 70, 14, 100, 34, (232, 220, 192))
    p.tri(105, 34, 130, 18, 155, 34, (216, 201, 168))
    p.rect(0, 34, 180, 10, (46, 107, 138))
    for i in range(9):
        p.line(10 + i * 20, 38, 20 + i * 20, 38, WHITE, 1)


def ill_italy(cv, x, y, w, h):
    p = Ill(cv, x, y, w, h, 180, 44)
    p.rect(0, 0, 180, 44, (239, 227, 200))
    p.rect(15, 20, 150, 8, (138, 74, 43))
    for i in range(5):
        p.rect(25 + i * 30, 28, 8, 8, BLACK)
    p.rect(60, 4, 60, 12, RED)
    p.text(90, 6, "SCIOPERO", 8, WHITE, "center")


def ill_jobs(cv, x, y, w, h):
    p = Ill(cv, x, y, w, h, 180, 44)
    p.rect(0, 0, 180, 44, SKY)
    p.rect(30, 24, 16, 16, TEAL)
    p.rect(55, 18, 16, 22, GREEN)
    p.rect(80, 12, 16, 28, GOLD)
    p.rect(105, 20, 16, 20, TEAL)
    p.line(30, 20, 55, 14, RED, 2)
    p.line(55, 14, 80, 8, RED, 2)
    p.line(80, 8, 105, 14, RED, 2)
    p.line(105, 14, 140, 4, RED, 2)
    p.tri(140, 4, 132, 4, 140, 12, RED)


def ill_bolton(cv, x, y, w, h):
    p = Ill(cv, x, y, w, h, 180, 44)
    p.rect(0, 0, 180, 44, (232, 224, 208))
    p.rect(25, 6, 130, 5, (138, 122, 91))
    for i in range(6):
        p.rect(38 + i * 20, 10, 8, 16, (138, 122, 91))
    p.rect(30, 26, 120, 6, (138, 122, 91))
    p.rect(82, 32, 16, 4, RED)


def ill_hormuz(cv, x, y, w, h):
    p = Ill(cv, x, y, w, h, 180, 44)
    p.rect(0, 0, 180, 44, (245, 217, 168))
    p.rect(15, 18, 110, 12, (91, 58, 30))
    p.rect(125, 14, 20, 16, (138, 74, 43))
    p.circ(160, 14, 7, BLACK)
    p.line(160, 5, 160, 23, BLACK, 2)
    p.line(151, 14, 169, 14, BLACK, 2)
    p.line(154, 8, 166, 20, BLACK, 1)
    p.line(166, 8, 154, 20, BLACK, 1)
    p.rect(0, 32, 180, 12, (46, 107, 138))
    for i in range(9):
        p.line(8 + i * 20, 36, 16 + i * 20, 36, WHITE, 1)


def ill_woolworths(cv, x, y, w, h):
    p = Ill(cv, x, y, w, h, 180, 44)
    p.rect(0, 0, 180, 44, (240, 237, 228))
    p.rect(15, 8, 60, 28, WHITE)
    cv.rect(int(p.X(15)), int(p.Y(8)), int(60 * p.sx), int(28 * p.sy),
           TEAL, 1)
    p.text(45, 12, "WAS $5", 9, RED, "center")
    p.text(45, 24, "NOW $5", 9, TEAL, "center")
    p.line(18, 10, 72, 34, RED, 2)
    p.rect(95, 14, 70, 18, GOLD)
    p.text(130, 18, "12 / 12", 10, INK, "center")


def ill_europe(cv, x, y, w, h):
    p = Ill(cv, x, y, w, h, 180, 44)
    p.rect(0, 0, 180, 44, (245, 230, 200))
    p.circ(30, 16, 10, SUN)
    p.rect(60, 10, 8, 26, RED)
    p.circ(64, 38, 5, RED)
    p.text(78, 14, "\u20ac112bn", 16, TEAL)
    p.line(120, 40, 140, 36, BROWN, 1)
    p.line(140, 36, 150, 40, BROWN, 1)
    p.line(150, 40, 170, 36, BROWN, 1)


def ill_flu(cv, x, y, w, h):
    p = Ill(cv, x, y, w, h, 180, 44)
    p.rect(0, 0, 180, 44, (228, 240, 232))
    p.rect(20, 8, 40, 28, WHITE)
    cv.rect(int(p.X(20)), int(p.Y(8)), int(40 * p.sx), int(28 * p.sy),
           GREEN, 2)
    p.rect(35, 14, 10, 16, RED)
    p.rect(30, 19, 20, 6, RED)
    p.circ(90, 16, 6, RED)
    p.circ(105, 26, 5, RED)
    p.circ(120, 14, 6, RED)
    p.circ(140, 26, 5, RED)
    p.circ(155, 16, 6, RED)


def ill_sydney(cv, x, y, w, h):
    p = Ill(cv, x, y, w, h, 180, 44)
    p.rect(0, 0, 180, 44, (252, 232, 184))
    p.circ(30, 18, 12, SUN)
    p.line(30, 2, 30, 6, SUN, 2)
    p.line(14, 18, 18, 18, SUN, 2)
    p.line(42, 18, 46, 18, SUN, 2)
    p.tri(90, 36, 100, 14, 110, 36, WHITE)
    p.tri(112, 36, 122, 10, 132, 36, WHITE)
    p.tri(134, 36, 144, 16, 154, 36, WHITE)
    p.rect(80, 36, 84, 4, (46, 107, 138))


def ill_chess(cv, x, y, w, h):
    p = Ill(cv, x, y, w, h, 180, 44)
    p.rect(0, 0, 180, 44, (237, 228, 240))
    p.rect(15, 6, 16, 16, WHITE)
    p.rect(31, 6, 16, 16, BLACK)
    p.rect(15, 22, 16, 16, BLACK)
    p.rect(31, 22, 16, 16, WHITE)
    cv.rect(int(p.X(15)), int(p.Y(6)), int(32 * p.sx), int(32 * p.sy),
           BLACK, 1)
    p.text(58, 12, "3\u20135", 20, TEAL)
    p.text(105, 10, "GAME 9", 9, INK)
    p.text(105, 22, "TODAY", 9, INK)


ILLUSTRATIONS = [ill_kyiv, ill_kim, ill_gaza_force, ill_gaza_floods,
                 ill_italy, ill_jobs, ill_bolton, ill_hormuz,
                 ill_woolworths, ill_europe, ill_flu, ill_sydney,
                 ill_chess]

# ---------------------------------------------------------------- world map
CONTINENTS = [
    [(18, 55), (30, 28), (55, 18), (85, 14), (120, 18), (150, 28),
     (168, 45), (160, 62), (140, 78), (120, 92), (100, 96), (80, 88),
     (55, 92), (35, 78)],
    [(95, 100), (120, 98), (135, 112), (128, 140), (112, 168),
     (95, 160), (82, 132)],
    [(195, 42), (218, 26), (248, 20), (275, 30), (290, 50), (272, 68),
     (240, 72), (210, 62)],
    [(228, 82), (255, 74), (282, 82), (292, 105), (280, 135),
     (258, 152), (238, 132), (228, 105)],
    [(295, 28), (330, 16), (375, 14), (415, 24), (442, 40), (448, 62),
     (425, 82), (390, 92), (350, 88), (318, 72), (298, 52)],
    [(392, 118), (428, 108), (452, 122), (458, 148), (438, 168),
     (408, 160), (392, 142)],
]
# (x, y, number, red?)
PINS = [(268, 44, "1", False), (392, 44, "2", False),
        (294, 62, "3", False), (302, 76, "4", True),
        (250, 72, "5", False), (76, 54, "6", False),
        (92, 70, "7", True), (320, 60, "8", False),
        (420, 152, "9", False), (240, 40, "10", False),
        (222, 36, "11", False), (440, 136, "12", True),
        (238, 58, "13", False)]


def draw_map(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, MAPSEA)
    sx, sy = w / 470.0, h / 190.0
    for poly in CONTINENTS:
        cv.poly([(x + px * sx, y + py * sy) for px, py in poly], MAPLAND)
    for px, py, num, red in PINS:
        cx, cy = int(x + px * sx), int(y + py * sy)
        cv.circle(cx, cy, 7, RED if red else TEAL)
        draw_text(cv, cx, cy - 4, num, 7, WHITE, "center")

# ---------------------------------------------------------------- stories
# (kicker, headline, body, source, badge, badge_bg, badge_fg)
STORIES = [
    ("KYIV, UKRAINE", "Kyiv holds a day of mourning",
     "Flags at half-mast as the capital honours the dead of three days "
     "of Russian attacks; Zelenskyy seeks more interceptors.",
     "BBC \u00b7 AL JAZEERA \u00b7 GUARDIAN", "CONFIRMED", TEAL, WHITE),
    ("CHINA - N. KOREA", "Kim returns home after China visit",
     "North Korea's leader crosses the border at dawn by private train "
     "after his first state visit to China, days after talks with Xi.",
     "KCNA \u00b7 YONHAP \u00b7 REUTERS", "OFFICIAL", GREEN, WHITE),
    ("GAZA", "First 500 troops for Gaza force",
     "A US-led force will deploy up to 500 troops to Rafah within "
     "60 days to secure roads and start disarming Hamas, its general says.",
     "REUTERS", "REPORTED", TEAL, WHITE),
    ("GAZA", "Floods hit 2,800 Gaza shelters",
     "Winter storms flood shelters across Gaza; a five-year-old boy "
     "drowned, the UN says.",
     "UN NEWS", "OFFICIAL", GREEN, WHITE),
    ("ITALY", "General strike halts Italy",
     "Rail, transit and schools stop nationwide over pay and the "
     "budget; flights only in protected windows.",
     "REUTERS \u00b7 US EMBASSY", "CONFIRMED", TEAL, WHITE),
    ("MARKETS", "US jobs report due at 13:30 UTC",
     "Economists expect about 86,000 new jobs and 4.1% unemployment, "
     "days before the Fed decides.",
     "BLS \u00b7 CNBC", "TODAY", GOLD, INK),
    ("WASHINGTON", "Bolton faces sentencing today",
     "John Bolton is sentenced in Maryland for keeping defence "
     "files; prosecutors seek five years.",
     "DOJ \u00b7 AL JAZEERA", "TODAY", GOLD, INK),
    ("THE GULF", "Iran claims new tanker mine hit",
     "Tehran says another tanker hit a sea mine leaving the Strait of "
     "Hormuz; no vessel is named.",
     "AL JAZEERA \u00b7 REUTERS", "CLAIM", RED, WHITE),
    ("AUSTRALIA", "Woolworths' discounts were a sham",
     "A court rules the supermarket misled shoppers: all 12 "
     "\"Prices Dropped\" tickets were fake discounts.",
     "FEDERAL COURT \u00b7 ACCC", "OFFICIAL", GREEN, WHITE),
    ("EUROPE", "Summer extremes to cost EU \u20ac112bn",
     "Heat, drought and floods will cut EU output by "
     "\u20ac112bn in 2026 \u2013 and \u20ac304bn a year by 2030.",
     "GUARDIAN \u00b7 NATURE", "OFFICIAL", GREEN, WHITE),
    ("ENGLAND", "Flu fills a record 3,834 beds a day",
     "England's flu admissions hit the highest early-December level "
     "on record, double last year.",
     "NHS \u00b7 GUARDIAN", "OFFICIAL", GREEN, WHITE),
    ("AUSTRALIA", "Sydney bakes at 41\u00b0C",
     "Western Sydney tops 40\u00b0C in an extreme heatwave; the Bureau "
     "of Meteorology warns it will linger.",
     "BOM \u00b7 GUARDIAN", "OFFICIAL", GREEN, WHITE),
    ("GENEVA", "Gukesh trails 3\u20135 into Game 9",
     "The champion must strike back in Game 9 today; Sindarov, two "
     "points clear, needs 2.5 more.",
     "FIDE", "TODAY", GOLD, INK),
]

BRIEFS = [
    "14 UN CONDEMNS DARFUR DRONE STRIKE",
    "15 GONZALEZ FLIES HOME AFTER 2 YEARS IN EXILE",
    "16 TRUMP SIGNS LAW TO SPEED GRID BUILDS",
    "17 SEOUL SHARES JUMP ON CHIP GAINS",
    "18 S. KOREA FINES 15 FOREIGN AIRLINES",
    "19 MONASH IVF HACKED, DATA FEARED STOLEN",
    "20 NZ TO CHAIR UAE TALKS TO JOIN CPTPP",
    "21 BANGLADESH PRESSES INDIA ON GANGA",
    "22 UNESCO BACKS ALGERIA IN RELIC ROW",
    "23 UNDP: HUMAN PROGRESS STALLED TO NEW LOW",
    "24 EU, FRANCE WIDEN SHADOW-SHIP CHECKS",
    "25 NASA CONTRACTOR ADMITS ROVER-WHEEL THEFT",
    "26 JAPAN FACE COLOMBIA IN U-17 LAST 16",
    "27 S. AFRICA U-17 SIDES OPEN COSAFA DEFENCE",
    "28 'KAITIAKITANGA' NAMED MOST BEAUTIFUL WORD",
    "29 BITCOIN STEADIES NEAR $55K AFTER ROUT",
]

STATS = [
    ("500", "FIRST GAZA-FORCE TROOPS"),
    ("2,800", "GAZA SHELTERS FLOODED"),
    ("13:30", "US JOBS REPORT DUE (UTC)"),
    ("41\u00b0C", "SYDNEY HEAT PEAK"),
    ("5\u20133", "SINDAROV LEADS GUKESH"),
    ("\u20ac112bn", "EU WEATHER COST 2026"),
]

TIMELINE = [
    ("00:15", "Gaza force: first 500 troops", 16),
    ("04:50", "UN: Gaza floods, 2,800 shelters", 215),
    ("DAWN", "Kim crosses home by train", 425),
    ("09:30", "Bolton sentencing", 615),
    ("13:30", "US jobs report", 750),
    ("15:00", "Chess Game 9, Geneva", 872),
]


def draw_card(cv, x, y, w, h, num, hero):
    kicker, headline, body, source, badge, bg, fg = STORIES[num - 1]
    cv.fill_rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, h, LGREY, 1)
    ih = 62 if hero else 40
    ILLUSTRATIONS[num - 1](cv, x, y, w, ih)
    cv.circle(x + 17, y + 16, 10, TEAL)
    draw_text(cv, x + 17, y + 11, str(num), 11, WHITE, "center")
    ty = y + ih + 4
    draw_text(cv, x + 7, ty, kicker, 9, RED)
    ty += 14
    hs = 12 if hero else 11
    for line in wrap(headline, hs, w - 14):
        draw_text(cv, x + 7, ty, line, hs, INK)
        ty += hs + 5
    ty += 1
    bs = 9 if hero else 8.5
    for line in wrap(body, bs, w - 14):
        draw_text(cv, x + 7, ty, line, bs, (51, 51, 51))
        ty += bs + 3
    sy = y + h - 13
    ss = 8 if hero else 7.5
    draw_text(cv, x + 7, sy, source, ss, GREY)
    bw = text_width(badge, ss) + 10
    bx = int(x + 7 + text_width(source, ss) + 6)
    cv.fill_rect(bx, sy - 1, int(bw), 12, bg)
    draw_text(cv, bx + 5, sy + 1, badge, ss, fg)


def build():
    cv = Canvas(W, H, PAPER)
    # ---- header
    cv.fill_rect(0, 0, W, 100, TEAL)
    draw_text(cv, 16, 12, "THE WORLD TODAY", 40, WHITE)
    draw_text(cv, 16, 64, "ONE DAY \u00b7 ONE PAGE \u00b7 EVERY STORY DATED",
              10, GOLD)
    draw_text(cv, 1008, 10, "FRIDAY, 4 DECEMBER 2026", 24, LGOLD,
              "right")
    draw_text(cv, 1008, 46, "13 STORIES \u00b7 6 CONTINENTS \u00b7 15 SOURCES",
              9, (191, 224, 210), "right")
    draw_text(cv, 1008, 60, "ALL DATED FRIDAY 4 DECEMBER 2026", 9,
              (191, 224, 210), "right")
    # ---- ticker
    cv.fill_rect(0, 100, W, 26, GOLD)
    draw_text(cv, 16, 106, "KYIV HOLDS DAY OF MOURNING", 10, DARKRED)
    tw = text_width("KYIV HOLDS DAY OF MOURNING ", 10)
    draw_text(cv, 16 + tw, 106,
              "\u00b7 KIM RETURNS HOME \u00b7 US JOBS DUE 13:30 UTC "
              "\u00b7 ITALY STRIKE \u00b7 SYDNEY 41\u00b0C \u00b7 BOLTON "
              "SENTENCED TODAY", 10, INK)
    # ---- stats strip
    cv.fill_rect(0, 126, W, 54, WHITE)
    for i, (num, lbl) in enumerate(STATS):
        cx = int((i + 0.5) * W / 6)
        draw_text(cv, cx, 134, num, 22, TEAL, "center")
        draw_text(cv, cx, 162, lbl, 8, GREY, "center")
        if i:
            cv.vline(int(i * W / 6), 132, 42, (227, 220, 198), 1)
    cv.hline(0, 178, W, TEAL, 2)
    # ---- timeline (the twist: the day as a clock)
    cv.fill_rect(0, 180, W, 44, CREAM)
    draw_text(cv, 16, 186, "FRIDAY, HOUR BY HOUR (UTC)", 9, TEAL)
    cv.hline(16, 208, W - 32, GOLD, 2)
    for tm, txt, ex in TIMELINE:
        full = tm + " " + txt
        twd = text_width(full, 8)
        cx = ex + twd / 2
        cv.circle(int(cx), 208, 4, TEAL)
        cv.ring(int(cx), 208, 6, GOLD, 1)
        draw_text(cv, ex, 212, tm, 8, DARKRED)
        draw_text(cv, ex + text_width(tm + " ", 8), 212, txt, 8, INK)
    cv.hline(0, 223, W, LGREY, 1)
    # ---- stories
    row1_y, row1_h = 230, 160
    row2_y, row2_h = 398, 154
    row3_y, row3_h = 560, 154
    for i in range(3):
        x = 12 + i * (328 + 8)
        draw_card(cv, x, row1_y, 328, row1_h, i + 1, True)
    for i in range(5):
        x = int(12 + i * (193.6 + 8))
        draw_card(cv, x, row2_y, 193, row2_h, i + 4, False)
    for i in range(5):
        x = int(12 + i * (193.6 + 8))
        draw_card(cv, x, row3_y, 193, row3_h, i + 9, False)
    # ---- bottom: map + briefs
    cv.fill_rect(12, 722, 508, 210, WHITE)
    cv.rect(12, 722, 508, 210, LGREY, 1)
    draw_text(cv, 20, 728, "WHERE IT HAPPENED \u2014 FRIDAY 4 DECEMBER 2026",
              10, TEAL)
    cv.hline(20, 742, 492, GOLD, 2)
    draw_map(cv, 31, 748, 470, 180)
    cv.fill_rect(528, 722, 484, 210, WHITE)
    cv.rect(528, 722, 484, 210, LGREY, 1)
    draw_text(cv, 536, 728,
              "ALSO ON FRIDAY 4 DECEMBER \u2014 16 MORE STORIES", 10, TEAL)
    cv.hline(536, 742, 468, GOLD, 2)
    for col in range(2):
        bx = 536 + col * 239
        by = 750
        for b in BRIEFS[col * 8:(col + 1) * 8]:
            num, _, rest = b.partition(" ")
            draw_text(cv, bx, by, num, 8.5, TEAL)
            nx = bx + text_width(num + " ", 8.5)
            by = draw_para(cv, nx, by, rest, 8.5, INK, 229 - (nx - bx), 11)
            by += 3
    # ---- date check
    cv.rect(12, 938, 1000, 38, RED, 2)
    draw_text(cv, 24, 948, "DATE CHECK", 11, RED)
    draw_para(cv, 150, 944,
              "LEFT OUT \u2014 NOT 4 DECEMBER: BUFFETT DIED 1 DEC \u00b7 "
              "HUANG SENATE HEARING 3 DEC \u00b7 KIM KEON HEE SENTENCED "
              "3 DEC \u00b7 NOBEL CHAIR OUSTED 2 DEC \u00b7 BITCOIN CRASH "
              "3 DEC \u00b7 TURKEY QUAKE 3 DEC \u00b7 INDIA BILLS 3 DEC "
              "\u00b7 KYIV MALL STRIKE 3 DEC (THE MOURNING DAY IS 4 DEC).",
              9, INK, 850, 12)
    # ---- footer
    draw_text(cv, W // 2, 986,
              "REPORTED 4 DEC 2026 \u2014 SOURCES: REUTERS, BBC, "
              "AL JAZEERA, GUARDIAN, KCNA, UN, NHS, FIDE, BOM, ACCC "
              "\u00b7 CONFIRMED 2+ OUTLETS \u00b7 OFFICIAL COURT/AGENCY "
              "\u00b7 CLAIM UNVERIFIED \u00b7 TODAY SCHEDULED",
              7.5, GREY, "center")
    draw_text(cv, W // 2, 1002,
              "MARKETS AT PRESS TIME: BITCOIN $55K \u00b7 BRENT $95.53 "
              "\u00b7 GOLD AT TWO-WEEK HIGH \u00b7 SCENES ARE EDITORIAL "
              "ILLUSTRATIONS, NOT PHOTOGRAPHS.",
              7.5, GREY, "center")
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
