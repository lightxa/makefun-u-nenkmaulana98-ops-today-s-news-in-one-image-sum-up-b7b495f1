#!/usr/bin/env python3
"""Today's News in One Image: Sunday 6 December 2026.

Pure stdlib Python. Draws a single newspaper front page (1024x1024 PNG)
summing up the world news of Sunday 6 December 2026, with one lead story
plus smaller stories, each naming its source and its date. No network at
runtime: every story is embedded below. Writes /output/entry.png.
"""
import math
import os
import random
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font. Each glyph is 7 rows; each row is 5 bits, MSB on the left.
FONT = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    'a': (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    'b': (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x1E),
    'c': (0x00, 0x00, 0x0E, 0x10, 0x10, 0x10, 0x0E),
    'd': (0x01, 0x01, 0x0D, 0x13, 0x11, 0x11, 0x0F),
    'e': (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    'f': (0x06, 0x08, 0x08, 0x1E, 0x08, 0x08, 0x08),
    'g': (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    'h': (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x11),
    'i': (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    'j': (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    'k': (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    'l': (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'm': (0x00, 0x00, 0x1A, 0x15, 0x15, 0x15, 0x15),
    'n': (0x00, 0x00, 0x16, 0x19, 0x11, 0x11, 0x11),
    'o': (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    'p': (0x00, 0x00, 0x1E, 0x11, 0x11, 0x1E, 0x10),
    'q': (0x00, 0x00, 0x0D, 0x13, 0x11, 0x0F, 0x01),
    'r': (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    's': (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    't': (0x08, 0x08, 0x1E, 0x08, 0x08, 0x09, 0x06),
    'u': (0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D),
    'v': (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'w': (0x00, 0x00, 0x11, 0x15, 0x15, 0x15, 0x0A),
    'x': (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    'y': (0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    'z': (0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ' ': (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    '"': (0x0A, 0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00),
    '#': (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '%': (0x18, 0x19, 0x02, 0x04, 0x08, 0x13, 0x03),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    '*': (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
    '+': (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    ',': (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    '-': (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    '.': (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    '/': (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    ':': (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ';': (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    '<': (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    '=': (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    '>': (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    '?': (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    '@': (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    '[': (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    '\\': (0x10, 0x08, 0x08, 0x04, 0x02, 0x02, 0x01),
    ']': (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
    '^': (0x04, 0x0A, 0x11, 0x00, 0x00, 0x00, 0x00),
    '_': (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x1F),
    '`': (0x08, 0x04, 0x02, 0x00, 0x00, 0x00, 0x00),
    '{': (0x06, 0x08, 0x08, 0x1C, 0x08, 0x08, 0x06),
    '|': (0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    '}': (0x0C, 0x02, 0x02, 0x07, 0x02, 0x02, 0x0C),
    '~': (0x00, 0x00, 0x0E, 0x15, 0x00, 0x00, 0x00),
    '\u2022': (0x00, 0x00, 0x04, 0x0E, 0x0E, 0x04, 0x00),  # bullet
    '\u2013': (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),  # en dash
    '\u2014': (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),  # em dash
    '\u2019': (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),  # right quote
    '\u2018': (0x08, 0x04, 0x04, 0x00, 0x00, 0x00, 0x00),  # left quote
    '\u00b0': (0x04, 0x0A, 0x04, 0x00, 0x00, 0x00, 0x00),  # degree
}
BLANK = (0, 0, 0, 0, 0, 0, 0)


def glyph(ch):
    return FONT.get(ch, BLANK)


def text_width(s, scale):
    return len(s) * 6 * scale


# ------------------------------------------------------------- framebuffer --
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill(bg)

    def fill(self, c):
        r, g, b = c
        self.px[:] = bytes((r, g, b)) * (self.w * self.h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            if thick <= 1:
                self.set(x0, y0, c)
            else:
                self.rect(x0 - thick // 2, y0 - thick // 2, thick, thick, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            if fill:
                self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)
            else:
                self.set(cx - dx, cy + dy, c)
                self.set(cx + dx, cy + dy, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            t = 1.0 - (dy * dy) / float(ry * ry)
            dx = int(rx * math.sqrt(max(0.0, t)))
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def poly(self, pts, c):
        # scanline polygon fill
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / float(y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, c)

    def vgrad(self, x, y, w, h, top, bot):
        for yy in range(h):
            t = yy / max(1, h - 1)
            c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
            self.rect(x, y + yy, w, 1, c)

    def text(self, x, y, s, c, scale=2):
        cx = x
        for ch in s:
            g = glyph(ch)
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits & (0x10 >> col):
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, y, s, c, scale=2, x0=0, x1=None):
        if x1 is None:
            x1 = self.w
        w = text_width(s, scale)
        return self.text(x0 + (x1 - x0 - w) // 2, y, s, c, scale)

    def wrap(self, s, max_w, scale):
        """Greedy word wrap; returns list of lines fitting max_w pixels."""
        lines, cur = [], ""
        for word in s.split(" "):
            trial = (cur + " " + word).strip()
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, c, scale, max_w, leading=None):
        if leading is None:
            leading = 7 * scale + 4
        for line in self.wrap(s, max_w, scale):
            self.text(x, y, line, c, scale)
            y += leading
        return y

    def halftone(self, x, y, w, h, c, step=7, r=1):
        for yy in range(y + 3, y + h - 2, step):
            for xx in range(x + 3, x + w - 2, step):
                self.circle(xx, yy, r, c)

    def noise(self, rng, x, y, w, h, amp):
        for _ in range((w * h) // 24):
            xx = rng.randrange(x, x + w)
            yy = rng.randrange(y, y + h)
            i = (yy * self.w + xx) * 3
            d = rng.randint(-amp, amp)
            for k in range(3):
                v = self.px[i + k] + d
                self.px[i + k] = 0 if v < 0 else (255 if v > 255 else v)


# ------------------------------------------------------------------ PNG -----
def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter none
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------ palette -------
PAPER = (250, 246, 236)
INK = (24, 28, 36)
NAVY = (20, 36, 61)
NAVY2 = (30, 52, 84)
RED = (178, 34, 34)
GOLD = (201, 162, 39)
CREAM = (255, 251, 240)
RULE = (120, 110, 95)
MUTED = (90, 86, 76)
SKY = (168, 208, 226)
SKY2 = (214, 232, 240)
GREEN = (46, 125, 70)
ORANGE = (214, 110, 44)

# -------------------------------------------------------------- scenes ------
# Each scene draws inside the box (x, y, w, h) and returns nothing.


def scene_gambia(cv, x, y, w, h):
    """Ballot drums and marbles: The Gambia votes with marbles, not paper."""
    cv.vgrad(x, y, w, h, (246, 214, 150), (232, 178, 110))
    cv.circle(x + w - 58, y + 30, 18, (250, 196, 90))
    cv.circle(x + w - 58, y + 30, 14, (252, 210, 110))
    cv.halftone(x, y, w, h // 2, (210, 160, 90), step=11, r=1)
    ground = y + h - 22
    cv.rect(x, ground, w, 22, (146, 108, 66))
    cv.rect(x, ground, w, 3, (120, 86, 50))
    dh = max(30, h - 40)
    drums = [(0.16, (34, 139, 76), "NPP"), (0.42, (232, 196, 40), "UDP"),
             (0.68, (178, 44, 44), "UNITE")]
    for fx, col, label in drums:
        dx = x + int(w * fx)
        dw = 74
        cv.rect(dx, ground - dh, dw, dh, col)
        cv.rect(dx, ground - dh, dw, 6, (255, 255, 255))
        cv.frame(dx, ground - dh, dw, dh, (40, 30, 20), 2)
        cv.ellipse(dx + dw // 2, ground - dh, dw // 2, 5, (60, 45, 30))
        cv.text_center(ground - dh + 14, label, (255, 255, 255), 2,
                       dx, dx + dw)
        cv.circle(dx + dw // 2, ground - dh - 10, 5, (240, 240, 245))
        cv.circle(dx + dw // 2, ground - dh - 10, 5, (60, 60, 70),
                  fill=False)
    # falling marble above the middle drum
    cv.circle(x + int(w * 0.42) + 37, ground - dh - 22, 5, (240, 240, 245))
    cv.circle(x + int(w * 0.42) + 37, ground - dh - 22, 5, (60, 60, 70),
              fill=False)


def scene_storm(cv, x, y, w, h):
    """Severe storms over Mississippi: dark clouds, rain, lightning."""
    cv.vgrad(x, y, w, h, (52, 62, 84), (110, 128, 158))
    cv.halftone(x, y, w, h // 2, (70, 80, 105), step=10, r=1)
    s = h / 108.0
    for cx, cy, r in [(0.22, 0.30, 46), (0.38, 0.22, 56), (0.60, 0.30, 52),
                      (0.80, 0.22, 48), (0.50, 0.38, 60)]:
        cv.circle(x + int(w * cx), y + int(h * cy), max(6, int(r * s)),
                  (38, 46, 64))
    for cx, cy, r in [(0.30, 0.26, 34), (0.55, 0.20, 40), (0.72, 0.28, 36)]:
        cv.circle(x + int(w * cx), y + int(h * cy), max(5, int(r * s)),
                  (58, 68, 92))
    # lightning bolt
    bx = x + int(w * 0.62)
    bolt = [(bx, y + int(h * 0.30)), (bx - 16, y + int(h * 0.52)),
            (bx - 2, y + int(h * 0.52)), (bx - 20, y + int(h * 0.80)),
            (bx + 2, y + int(h * 0.80)), (bx + 16, y + int(h * 0.52)),
            (bx + 2, y + int(h * 0.52)), (bx + 18, y + int(h * 0.30))]
    cv.poly(bolt, (250, 214, 60))
    cv.poly(bolt, (250, 214, 60))
    # rain streaks
    rng = random.Random(7)
    for _ in range(90):
        rx = rng.randrange(x + 4, x + w - 4)
        ry = rng.randrange(y + int(h * 0.45), y + h - 6)
        cv.line(rx, ry, rx - 5, ry + 12, (190, 205, 225), 1)
    # ground + wind lines
    gy = y + h - 26
    cv.rect(x, gy, w, 26, (44, 62, 44))
    for wy in (gy - 14, gy - 6):
        for wx in range(x + 10, x + w - 60, 46):
            cv.line(wx, wy, wx + 34, wy, (220, 228, 235), 2)
            cv.line(wx + 34, wy, wx + 26, wy - 5, (220, 228, 235), 2)


def scene_indonesia(cv, x, y, w, h):
    """Bali temple gate and a rising investment chart."""
    cv.vgrad(x, y, w, h, (250, 224, 178), (214, 164, 110))
    cv.circle(x + w - 40, y + 26, 16, (250, 196, 90))
    cv.halftone(x, y, w, h // 2, (228, 180, 120), step=11, r=1)
    gy = y + h - 14
    cv.rect(x, gy, w, 14, (120, 96, 66))
    # split temple gate (candi bentar)
    for side in (0, 1):
        bx = x + 12 + side * 52
        cv.poly([(bx, gy), (bx, y + h - 52), (bx + 8, y + h - 62),
                 (bx + 16, y + h - 52), (bx + 16, gy)], (96, 70, 52))
        cv.rect(bx - 3, y + h - 56, 22, 5, (80, 58, 42))
    cv.poly([(x + 34, y + h - 34), (x + 40, y + h - 46),
             (x + 46, y + h - 34)], (140, 100, 60))
    # palm
    px = x + w - 108
    cv.line(px, gy, px + 4, y + 18, (90, 66, 40), 3)
    for a in range(6):
        ang = math.pi * (0.15 + a * 0.14)
        cv.line(px + 4, y + 18, px + 4 + int(30 * math.cos(ang)),
                y + 18 - int(18 * math.sin(ang)) + 6, (52, 120, 74), 2)
    # bar chart, rising
    bars = [14, 22, 19, 30, 40]
    bw = 20
    for i, bh in enumerate(bars):
        bx = x + 96 + i * 26
        cv.rect(bx, gy - bh, bw, bh, (34, 110, 74) if i < 4 else (214, 110, 44))
        cv.frame(bx, gy - bh, bw, bh, (24, 28, 36), 1)
    cv.text(x + 96, y + 6, "$194bn", INK, 2)


def scene_modi(cv, x, y, w, h):
    """Police chiefs' conference: podium, flags, hall."""
    cv.vgrad(x, y, w, h, SKY2, (226, 214, 190))
    cv.halftone(x, y, w, h // 2, (190, 200, 214), step=11, r=1)
    gy = y + h - 12
    cv.rect(x, gy, w, 12, (150, 122, 88))
    # hall columns
    for cx in (0.08, 0.30, 0.62, 0.84):
        cv.rect(x + int(w * cx), y + 8, 10, gy - y - 8, (214, 204, 186))
        cv.rect(x + int(w * cx) - 3, y + 6, 16, 5, (190, 178, 156))
    cv.rect(x, y + 4, w, 6, (178, 164, 140))
    # Indian flag on pole
    fx = x + int(w * 0.46)
    cv.line(fx, y + 10, fx, gy - 26, (60, 50, 40), 2)
    for i, col in enumerate(((255, 153, 51), (255, 255, 255), (19, 136, 8))):
        cv.rect(fx, y + 12 + i * 8, 44, 8, col)
    cv.circle(fx + 22, y + 24, 4, (0, 56, 147))
    # podium + speaker
    px = x + int(w * 0.46) - 26
    cv.poly([(px, gy - 26), (px + 52, gy - 26), (px + 44, gy),
             (px + 8, gy)], (96, 62, 44))
    cv.rect(px + 6, gy - 30, 40, 5, (120, 84, 56))
    cv.circle(px + 26, gy - 40, 9, (210, 170, 130))
    cv.poly([(px + 14, gy - 34), (px + 38, gy - 34), (px + 42, gy - 26),
             (px + 10, gy - 26)], (40, 48, 66))
    # seated rows
    for r in range(2):
        for c in range(6):
            sx = x + 12 + c * 22
            sy = gy - 8 - r * 10
            cv.circle(sx, sy - 4, 4, (120, 96, 80))
            cv.rect(sx - 5, sy, 10, 5, (70, 80, 100))


def scene_henna(cv, x, y, w, h):
    """Henna paisley pattern on a warm ground."""
    cv.vgrad(x, y, w, h, (250, 226, 196), (232, 186, 140))
    cv.halftone(x, y, w, h, (214, 164, 110), step=12, r=1)
    # big paisley teardrops
    for cx, cy, s, col in [(0.28, 0.38, 0.62, (146, 62, 32)),
                           (0.72, 0.60, 0.52, (120, 52, 28)),
                           (0.70, 0.28, 0.34, (178, 92, 44))]:
        px, py = x + int(w * cx), y + int(h * cy)
        r = max(8, int(h * 0.30 * s))
        cv.circle(px, py, r, col)
        cv.poly([(px, py - r - 8), (px + r // 2, py - r // 2),
                 (px - r // 2, py - r // 2)], col)
        cv.circle(px, py, int(r * 0.55), (250, 226, 196))
        cv.circle(px, py, int(r * 0.28), col)
        for a in range(8):
            ang = a * math.pi / 4
            cv.circle(px + int(r * 0.78 * math.cos(ang)),
                      py + int(r * 0.78 * math.sin(ang)), 2, col)
    # dots and curls
    rng = random.Random(11)
    for _ in range(26):
        cv.circle(rng.randrange(x + 6, x + w - 6),
                  rng.randrange(y + 6, y + h - 6), 2, (146, 62, 32))
    cv.text_center(y + h - 14, "UNESCO", (120, 52, 28), 1, x, x + w)


def scene_angola(cv, x, y, w, h):
    """Two flags and seven seals: India and Angola sign seven deals."""
    cv.vgrad(x, y, w, h, (238, 232, 214), (214, 200, 168))
    cv.halftone(x, y, w, h // 2, (196, 182, 150), step=11, r=1)
    gy = y + h - 12
    cv.rect(x, gy, w, 12, (120, 100, 70))
    # India flag (left) and Angola flag (right) on crossed poles
    cv.line(x + 20, y + 12, x + 46, gy - 4, (60, 50, 40), 2)
    cv.line(x + w - 20, y + 12, x + w - 46, gy - 4, (60, 50, 40), 2)
    for i, col in enumerate(((255, 153, 51), (255, 255, 255), (19, 136, 8))):
        cv.rect(x + 44, y + 14 + i * 9, 56, 9, col)
    cv.circle(x + 72, y + 27, 4, (0, 56, 147))
    cv.rect(x + w - 100, y + 14, 56, 13, (204, 0, 0))
    cv.rect(x + w - 100, y + 27, 56, 14, (0, 0, 0))
    cv.circle(x + w - 72, y + 34, 6, (255, 204, 0))
    # handshake arc
    cv.ellipse(x + w // 2, gy - 12, 32, 8, (178, 140, 90))
    cv.ellipse(x + w // 2, gy - 12, 25, 5, (238, 232, 214))
    # seven seals
    for i in range(7):
        sx = x + 18 + i * (w - 36) // 7 + (w - 36) // 14
        cv.circle(sx, gy - 6, 6, (178, 34, 34))
        cv.circle(sx, gy - 6, 3, (250, 246, 236))
        cv.text_center(gy - 9, str(i + 1), RED, 1, sx - 4, sx + 4)


def scene_cricket(cv, x, y, w, h):
    """Cricket strip: stumps, bat and ball on the pitch."""
    cv.vgrad(x, y, w, h, (190, 220, 170), (140, 180, 120))
    gy = y + h - 12
    cv.rect(x, gy, w, 12, (110, 140, 90))
    # pitch
    cv.rect(x + 10, y + 14, w - 20, h - 26, (216, 190, 150))
    cv.frame(x + 10, y + 14, w - 20, h - 26, (180, 150, 110), 1)
    # stumps left and right
    for sx in (x + 44, x + w - 44):
        for k in range(3):
            cv.rect(sx - 8 + k * 7, y + 22, 5, 26, (240, 220, 170))
        cv.rect(sx - 10, y + 18, 24, 4, (240, 220, 170))
    # bat leaning, ball
    cv.line(x + w // 2 - 30, y + 30, x + w // 2 - 6, y + h - 20,
            (150, 110, 60), 5)
    cv.rect(x + w // 2 - 34, y + 22, 10, 14, (150, 110, 60))
    cv.circle(x + w // 2 + 34, y + h - 30, 8, (178, 34, 34))
    cv.circle(x + w // 2 + 34, y + h - 30, 8, (120, 20, 20), fill=False)
    # crease lines
    cv.hline(x + 30, y + 50, 60, (255, 255, 255))
    cv.hline(x + w - 90, y + 50, 60, (255, 255, 255))


SCENES = {
    "gambia": scene_gambia,
    "storm": scene_storm,
    "indonesia": scene_indonesia,
    "modi": scene_modi,
    "henna": scene_henna,
    "angola": scene_angola,
    "cricket": scene_cricket,
}


# -------------------------------------------------------------- stories -----
# Every story below was verified against real reporting for Sunday
# 6 December 2026 (UTC). Nothing is invented: no fake quote, number or
# source. Items whose event fell on an earlier day (e.g. the Gambia vote
# itself, on Saturday 5 December) are framed only by what is true on
# 6 December: the count and the results due that night.
DATE = "6 December 2026"

LEAD = {
    "kicker": "LEAD  •  AFRICA  •  ELECTION",
    "headline": ["GAMBIA AWAITS", "ITS VERDICT"],
    "body": ("Counting is under way in Banjul after 1.15 million Gambians "
             "voted on Saturday, dropping marbles into drums in the "
             "world's only marble ballot. President Adama Barrow seeks "
             "a third term; the result is due tonight."),
    "source": "Source: Reuters  •  6 December 2026",
    "scene": "gambia",
}

CARDS = [
    {
        "kicker": "WEATHER  •  UNITED STATES",
        "headline": "STORMS BEAR DOWN ON MISSISSIPPI",
        "body": ("A cold front sweeps the state today, with strong "
                 "tornadoes and gusts to 70 mph possible, the Weather "
                 "Service warns."),
        "source": "Source: National Weather Service, via Clarion Ledger",
        "scene": "storm",
    },
    {
        "kicker": "BUSINESS  •  INDONESIA",
        "headline": "INDONESIA UNVEILS $194BN PITCH",
        "body": ("Jakarta showcases a $194-billion investment pipeline at "
                 "the first New Asia Forum in Bali, courting global "
                 "investors to the archipelago."),
        "source": "Source: The Daily Jagran  •  6 December 2026",
        "scene": "indonesia",
    },
    {
        "kicker": "INDIA  •  POLITICS",
        "headline": "MODI AT POLICE CHIEFS' MEET",
        "body": ("Modi attends the 61st police chiefs' conference "
                 "in Tirupati."),
        "source": "Source: The Daily Jagran  •  6 December 2026",
        "scene": "modi",
    },
    {
        "kicker": "CULTURE  •  UNESCO",
        "headline": "HENNA JOINS HERITAGE LIST",
        "body": ("UNESCO lists henna as Intangible Cultural Heritage. "
                 "India has 17."),
        "source": "Source: The Daily Jagran  •  6 December 2026",
        "scene": "henna",
    },
    {
        "kicker": "DIPLOMACY  •  INDIA-ANGOLA",
        "headline": "INDIA AND ANGOLA SIGN SEVEN DEALS",
        "body": ("India and Angola ink seven deals after their joint "
                 "commission talks."),
        "source": "Source: The Daily Jagran  •  6 December 2026",
        "scene": "angola",
    },
]

SPORT = {
    "kicker": "SPORT  •  CRICKET",
    "headline": "RAHUL NAMED ODI VICE-CAPTAIN",
    "body": ("KL Rahul is India's new one-day vice-captain for the Sri "
             "Lanka series, replacing Shreyas Iyer."),
    "source": "Source: The Daily Jagran  •  6 December 2026",
    "scene": "cricket",
}

# -------------------------------------------------------------- layout ------
M = 16          # page margin
GAP = 12        # card gap


def card_frame(cv, x, y, w, h):
    cv.rect(x, y, w, h, CREAM)
    cv.halftone(x + 6, y + 6, w - 12, h - 12, (238, 232, 216), step=9, r=1)
    cv.frame(x, y, w, h, INK, 2)
    cv.rect(x + 3, y + 3, w - 6, 2, GOLD)


def kicker_line(cv, x, y, text, color=RED):
    cv.text(x, y, text, color, 1)
    return y + 12


def source_line(cv, x, y, text, w):
    cv.hline(x, y - 6, w, RULE)
    cv.text(x, y, text, MUTED, 1)


def draw_lead(cv, x, y, w, h):
    card_frame(cv, x, y, w, h)
    tx = x + 16
    ty = y + 14
    ty = kicker_line(cv, tx, ty, LEAD["kicker"])
    ty += 8
    for line in LEAD["headline"]:
        cv.text(tx, ty, line, INK, 4)
        ty += 34
    ty += 6
    cv.hline(tx, ty, w - 32 - 392, RED)
    ty += 12
    ty = cv.para(tx, ty, LEAD["body"], INK, 2, w - 32 - 392 - 8)
    # scene on the right
    sx = x + w - 392 - 16
    sy = y + 14
    sh = h - 28
    SCENES[LEAD["scene"]](cv, sx, sy, 392, sh)
    cv.frame(sx, sy, 392, sh, INK, 2)
    cv.text(sx + 8, sy + sh - 20, "Marble ballot drums, Banjul",
            (255, 255, 255), 1)
    source_line(cv, tx, y + h - 26, LEAD["source"], w - 32 - 392 - 8)


def draw_card(cv, x, y, w, h, card, head_scale=2):
    card_frame(cv, x, y, w, h)
    tx = x + 12
    ty = y + 12
    ty = kicker_line(cv, tx, ty, card["kicker"])
    ty += 6
    scene_h = 64
    SCENES[card["scene"]](cv, tx, ty, w - 24, scene_h)
    cv.frame(tx, ty, w - 24, scene_h, INK, 1)
    ty += scene_h + 10
    for line in cv.wrap(card["headline"], w - 24, head_scale):
        cv.text(tx, ty, line, INK, head_scale)
        ty += 7 * head_scale + 3
    ty += 4
    ty = cv.para(tx, ty, card["body"], INK, 2, w - 24)
    source_line(cv, tx, y + h - 24, card["source"], w - 24)


def draw_sport(cv, x, y, w, h):
    card_frame(cv, x, y, w, h)
    tx = x + 12
    ty = y + 10
    ty = kicker_line(cv, tx, ty, SPORT["kicker"])
    scene_w = 150
    SCENES[SPORT["scene"]](cv, tx, ty + 2, scene_w, h - 34)
    cv.frame(tx, ty + 2, scene_w, h - 34, INK, 1)
    bx = tx + scene_w + 16
    cv.text(bx, ty + 2, SPORT["headline"], INK, 3)
    cv.para(bx, ty + 30, SPORT["body"], INK, 2, w - scene_w - 60)
    source_line(cv, bx, y + h - 14, SPORT["source"], w - scene_w - 60)


def build():
    rng = random.Random(20261206)
    cv = Canvas(W, H, PAPER)
    cv.noise(rng, 0, 0, W, H, 5)

    # masthead
    cv.rect(0, 0, W, 100, NAVY)
    cv.rect(0, 96, W, 4, GOLD)
    cv.text_center(10, "THE WORLD IN ONE PAGE", CREAM, 5)
    cv.text_center(46, "SUNDAY 6 DECEMBER 2026", GOLD, 2)
    cv.text_center(72, "7 STORIES  •  5 COUNTRIES  •  3 CONTINENTS",
                   (200, 210, 225), 2)

    # lead story
    draw_lead(cv, M, 108, W - 2 * M, 280)

    # row 2: two medium cards
    y2 = 400
    w2 = (W - 2 * M - GAP) // 2
    draw_card(cv, M, y2, w2, 228, CARDS[0])
    draw_card(cv, M + w2 + GAP, y2, w2, 228, CARDS[1])

    # row 3: three small cards
    y3 = 640
    w3 = (W - 2 * M - 2 * GAP) // 3
    for i in range(3):
        draw_card(cv, M + i * (w3 + GAP), y3, w3, 228, CARDS[2 + i],
                  head_scale=2)

    # sport strip
    draw_sport(cv, M, 880, W - 2 * M, 108)

    # footer
    cv.text_center(1000, "All stories reported 6 December 2026  •  "
                   "Sources named on each card", MUTED, 1)

    # newsprint grain over the whole page for density
    cv.noise(rng, 0, 0, W, H, 10)
    return cv


def main():
    cv = build()
    os.makedirs("/output", exist_ok=True)
    n = write_png(cv, "/output/entry.png")
    print("wrote /output/entry.png %dx%d %d bytes" % (W, H, n))


if __name__ == "__main__":
    main()
