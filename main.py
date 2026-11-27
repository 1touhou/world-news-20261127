#!/usr/bin/env python3
"""News image for Friday 27 November 2026.

Draws a one-page newspaper front page: a masthead naming the date,
then six full-width story bands, each with a pictogram, a section tag,
a headline and a two-line summary. Pure Python 3.13 standard library:
the picture is rasterised into an RGB buffer and encoded as PNG with
zlib + struct. No fonts are loaded from disk; lettering uses a small
5x7 bitmap alphabet defined below. The output is deterministic.
"""

import os
import struct
import zlib

W = 1024
H = 1024

NAVY = (20, 38, 74)
GOLD = (212, 175, 90)
PAPER = (247, 242, 231)
PAPER2 = (238, 231, 216)
INK = (24, 24, 28)
GREY = (92, 92, 100)
WHITE = (255, 255, 255)
FOOT = (16, 30, 58)

# ---------------------------------------------------------------- font

# Each glyph is 7 rows of 5 bits, "#" = on, "." = off.
_GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}


def glyph_rows(ch):
    return _GLYPHS.get(ch, _GLYPHS["?"])


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap_words(text, max_px, scale):
    """Greedy word wrap; returns a list of lines fitting max_px."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_px or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas

class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def rect(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, colour)

    def hline(self, x, y, length, colour, thick=1):
        self.rect(x, y, length, thick, colour)

    def vline(self, x, y, length, colour, thick=1):
        self.rect(x, y, thick, length, colour)

    def line(self, x0, y0, x1, y1, colour, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        steps = max(dx, dy, 1)
        for i in range(steps + 1):
            x = x0 + (x1 - x0) * i // steps
            y = y0 + (y1 - y0) * i // steps
            self.rect(x - thick // 2, y - thick // 2, thick, thick, colour)

    def disc(self, cx, cy, r, colour):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, colour)

    def ring(self, cx, cy, r, colour, thick=3):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - thick) ** 2 <= d2 <= r * r:
                    self.set(xx, yy, colour)

    def triangle(self, x0, y0, x1, y1, x2, y2, colour):
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if den == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / den
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / den
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set(xx, yy, colour)

    def glyph(self, x, y, ch, scale, colour):
        for r, row in enumerate(glyph_rows(ch)):
            for c, bit in enumerate(row):
                if bit == "1":
                    self.rect(x + c * scale, y + r * scale, scale, scale, colour)

    def text(self, x, y, s, scale, colour):
        s = s.upper()
        for i, ch in enumerate(s):
            self.glyph(x + i * 6 * scale, y, ch, scale, colour)
        return x + text_width(s, scale)

    def text_centred(self, cx, y, s, scale, colour):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, colour)

    def paragraph(self, x, y, s, scale, colour, max_px, leading):
        yy = y
        for line in wrap_words(s, max_px, scale):
            self.text(x, yy, line, scale, colour)
            yy += 7 * scale + leading
        return yy


# ---------------------------------------------------------------- icons

def icon_shield(cv, x, y, s, colour):
    # A shield with a star: defence / deterrence.
    cv.rect(x + 18, y + 8, 44, 34, colour)
    cv.triangle(x + 18, y + 42, x + 18 + 44,
                y + 42, x + 18 + 22, y + 66, colour)
    cv.disc(x + 40, y + 26, 9, PAPER)
    cv.disc(x + 40, y + 26, 4, colour)


def icon_drone(cv, x, y, s, colour):
    # Quadcopter seen from above.
    cv.rect(x + 28, y + 26, 24, 14, colour)
    cv.line(x + 8, y + 12, x + 72, y + 54, colour, 3)
    cv.line(x + 72, y + 12, x + 8, y + 54, colour, 3)
    for cx, cy in ((10, 12), (70, 12), (10, 54), (70, 54)):
        cv.ring(x + cx, y + cy, 10, colour, 3)
    cv.disc(x + 40, y + 33, 4, GOLD)


def icon_storm(cv, x, y, s, colour):
    # Cloud, rain and a lightning bolt.
    cv.disc(x + 26, y + 28, 16, colour)
    cv.disc(x + 48, y + 20, 18, colour)
    cv.disc(x + 60, y + 32, 13, colour)
    cv.rect(x + 12, y + 28, 58, 14, colour)
    for i, rx in enumerate((16, 32, 48, 64)):
        cv.vline(x + rx, y + 48, 10, colour, 3)
    cv.triangle(x + 44, y + 44, x + 56, y + 44, x + 48, y + 66, GOLD)
    cv.triangle(x + 50, y + 52, x + 38, y + 52, x + 48, y + 70, GOLD)


def icon_cyber(cv, x, y, s, colour):
    # A monitor with a warning triangle.
    cv.rect(x + 10, y + 12, 60, 40, colour)
    cv.rect(x + 16, y + 18, 48, 28, PAPER)
    cv.rect(x + 34, y + 52, 12, 10, colour)
    cv.rect(x + 24, y + 62, 32, 5, colour)
    cv.triangle(x + 40, y + 20, x + 54, y + 42, x + 26, y + 42, (178, 38, 30))
    cv.rect(x + 39, y + 27, 3, 8, WHITE)
    cv.rect(x + 39, y + 37, 3, 3, WHITE)


def icon_coins(cv, x, y, s, colour):
    # A stack of coins stamped EU.
    for i, cy in enumerate((52, 40, 28)):
        cv.disc(x + 40, y + cy, 15, colour)
        cv.ring(x + 40, y + cy, 15, GOLD if i == 2 else PAPER, 2)
    cv.text(x + 27, y + 18, "EU", 2, WHITE)


def icon_scales(cv, x, y, s, colour):
    # Scales of justice.
    cv.vline(x + 40, y + 8, 52, colour, 4)
    cv.hline(x + 14, y + 12, 52, colour, 4)
    cv.rect(x + 28, y + 60, 24, 5, colour)
    for cx in (16, 64):
        cv.line(x + cx, y + 14, x + cx, y + 34, colour, 2)
        cv.triangle(x + cx - 12, y + 34, x + cx + 12, y + 34,
                    x + cx, y + 48, colour)
    cv.disc(x + 40, y + 8, 5, GOLD)


ICONS = {
    "shield": icon_shield,
    "drone": icon_drone,
    "storm": icon_storm,
    "cyber": icon_cyber,
    "coins": icon_coins,
    "scales": icon_scales,
}


# ---------------------------------------------------------------- stories

# (tag, accent, icon, headline, summary)
STORIES = [
    ("UKRAINE", (178, 38, 30), "shield",
     "TRUMP TELLS PUTIN: PULL BACK",
     "Trump says he urged Putin in China to end military aggression "
     "in Europe. Zelenskyy warns Russia is readying a new mass strike."),
    ("GULF", (194, 87, 11), "drone",
     "DRONE STRIKE KILLS TWO IN KUWAIT",
     "Two Italian technicians die in a drone attack on a Kuwaiti "
     "facility. Iran denies responsibility as Gulf tensions rise."),
    ("USA", (47, 102, 144), "storm",
     "THANKSGIVING STORM CUTS POWER",
     "A storm disrupts Thanksgiving travel: about 400 flights "
     "cancelled, over 2,000 delayed, 724,000 homes without power."),
    ("MEDIA", (106, 63, 160), "cyber",
     "CYBERATTACK HITS NEWS AGENCY AFP",
     "AFP takes its Forum content platform offline after an overnight "
     "attack. Who is behind it is not yet known."),
    ("EUROPE", (46, 125, 50), "coins",
     "EU SPLIT OVER 45BN UKRAINE LOAN",
     "EU leaders struggle at a Brussels summit over a new 45 billion "
     "euro loan for Ukraine. 24 states back the plan."),
    ("JUSTICE", (15, 118, 110), "scales",
     "DUTERTE FACES ICC TRIAL MONDAY",
     "Ex-president Duterte goes on trial in The Hague over drug-war "
     "killings. Families of victims travel to attend."),
]


def tint(colour, bg, f=0.82):
    return tuple(int(bg[i] + (colour[i] - bg[i]) * (1 - f)) for i in range(3))


def draw_page(cv):
    # Masthead.
    cv.rect(0, 0, W, 148, NAVY)
    cv.text_centred(W // 2, 18, "THE WORLD IN ONE PICTURE", 2, GOLD)
    cv.hline(72, 46, W - 144, GOLD, 2)
    cv.text_centred(W // 2, 60, "27 NOVEMBER 2026", 4, WHITE)
    cv.text_centred(W // 2, 108, "FRIDAY  -  SIX STORIES FROM AROUND THE WORLD", 2, (200, 205, 220))

    # Six story bands.
    top, bottom = 148, 1000
    band_h = (bottom - top) // len(STORIES)
    for i, (tag, accent, icon, headline, summary) in enumerate(STORIES):
        y0 = top + i * band_h
        bg = PAPER if i % 2 == 0 else PAPER2
        cv.rect(0, y0, W, band_h, bg)
        cv.hline(0, y0, W, accent, 3)
        # Icon box.
        cv.rect(16, y0 + 11, 120, 120, tint(accent, bg))
        cv.rect(16, y0 + 11, 120, 120, accent)  # frame pass below overwrites
        cv.rect(18, y0 + 13, 116, 116, tint(accent, bg))
        ICONS[icon](cv, 16 + 20, y0 + 11 + 26, 1, accent)
        # Tag chip.
        chip_w = text_width(tag, 2) + 20
        cv.rect(152, y0 + 14, chip_w, 24, accent)
        cv.text(162, y0 + 19, tag, 2, WHITE)
        # Headline and summary.
        cv.paragraph(152, y0 + 48, headline, 3, INK, 840, 6)
        cv.paragraph(152, y0 + 48 + 30, summary, 2, GREY, 840, 5)

    # Footer.
    cv.rect(0, 1000, W, 24, FOOT)
    cv.text_centred(W // 2, 1005, "SOURCES: AL JAZEERA - REUTERS - NDTV - THE HINDU", 1, (190, 195, 210))


# ---------------------------------------------------------------- png

def encode_png(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas(W, H, PAPER)
    draw_page(cv)
    data = encode_png(cv)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)
    print("wrote %d bytes" % len(data))


if __name__ == "__main__":
    main()
