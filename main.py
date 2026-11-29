#!/usr/bin/env python3
"""news-image-20261129 entry: a program that draws a one-page newspaper
front page summing up the world news of Sunday 29 November 2026 and writes
it to /output/entry.png.

Python 3.13 standard library only (os, struct, zlib). The picture is
rendered pixel by pixel into an RGB buffer and encoded as a PNG by hand, so
the program is fully deterministic: two runs write byte-identical files.
No network, no files read, no clock, no randomness anywhere.

Stories shown (all events that happened, or were first reported, on
29 November 2026, as reported that day):
  lead   Spain votes in a snap general election (PP ahead in the polls,
         may need Vox to govern; 38.7m voters, 350 seats)
  1      Afghanistan: explosion beside a school in Asadabad, Kunar -
         10 killed, 110 wounded, mostly children
  2      Myanmar: air strike on a wedding venue in Moe Bye, Shan state -
         at least 21 killed, including five children
  3      Ukraine: Russia says it downed 1,246 Ukrainian drones
         overnight; at least 10 killed in Ukraine
  4      Taiwan: opposition KMT wins 11 of 22 local races; the nuclear
         referendum passes with 62% voting yes
  5      USA: Black Friday online sales hit a record $13.1 billion,
         up 11%
  6      USA: magnitude 5.0 earthquake off Manhattan Beach, Los Angeles -
         no major damage
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# --- palette -------------------------------------------------------------
PAPER = (247, 243, 234)   # warm newsprint
INK = (18, 22, 36)        # near-black navy
NAVY = (15, 30, 62)       # masthead / footer band
NAVY2 = (26, 52, 96)
RED = (176, 32, 32)       # headline red / rules
RED2 = (216, 52, 44)
GOLD = (206, 164, 48)
GOLD2 = (236, 200, 92)
SKY = (150, 200, 230)
SKY2 = (208, 234, 246)
SKY3 = (232, 244, 250)
DUSK = (238, 196, 150)
DUSK2 = (248, 224, 196)
NIGHT = (14, 24, 52)
NIGHT2 = (30, 46, 88)
CREAM = (240, 228, 196)
GREEN = (74, 128, 66)
GREEN2 = (46, 96, 58)
TEAL = (18, 120, 116)
ORANGE = (232, 116, 28)
YELLOW = (244, 196, 48)
GREY = (120, 124, 132)
GREY2 = (88, 92, 102)
WHITE = (255, 255, 255)
BLACK = (10, 10, 12)

# --- 5x7 bitmap font -----------------------------------------------------
# Each glyph is 7 rows; each row is a 5-bit integer, bit 4 = leftmost pixel.
# Only capitals, digits and common punctuation are needed: every label in
# this picture is set in capitals, as a newspaper headline would be.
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
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '-': (0, 0, 0, 0x1F, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ',': (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ':': (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    '?': (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    '%': (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    '/': (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    '+': (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    '=': (0, 0, 0x1F, 0, 0x1F, 0, 0),
    '*': (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
}


# --- canvas ----------------------------------------------------------------
class Canvas:
    """An RGB pixel buffer with small flat-vector drawing primitives."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(bg) * (w * h)

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = c[0]
            self.buf[i + 1] = c[1]
            self.buf[i + 2] = c[2]

    def rect(self, x0, y0, x1, y1, c):
        """Filled rectangle, x1/y1 exclusive, clipped to the canvas."""
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            row = bytes(c) * (x1 - x0)
            self.buf[i:i + len(row)] = row

    def frame(self, x0, y0, x1, y1, c, t=2):
        self.rect(x0, y0, x1, y0 + t, c)
        self.rect(x0, y1 - t, x1, y1, c)
        self.rect(x0, y0, x0 + t, y1, c)
        self.rect(x1 - t, y0, x1, y1, c)

    def line(self, x0, y0, x1, y1, c):
        """Bresenham line, 1px thick."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def thick_line(self, x0, y0, x1, y1, c, t=3):
        r = t // 2
        for ox in range(-r, r + 1):
            for oy in range(-r, r + 1):
                self.line(x0 + ox, y0 + oy, x1 + ox, y1 + oy, c)

    def circle(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int((r * r - dy * dy) ** 0.5) if abs(dy) <= r else -1
            if dx >= 0:
                self.rect(cx - dx, y, cx + dx + 1, y + 1, c)

    def ring(self, cx, cy, r, c, t=3):
        for y in range(cy - r - t, cy + r + t + 1):
            for x in range(cx - r - t, cx + r + t + 1):
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                if r - t / 2 <= d <= r + t / 2:
                    self.px(x, y, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(cy - ry, cy + ry + 1):
            dy = (y - cy) / ry
            if abs(dy) > 1:
                continue
            dx = int(rx * (1 - dy * dy) ** 0.5)
            self.rect(cx - dx, y, cx + dx + 1, y + 1, c)

    def poly(self, pts, c):
        """Scanline-filled polygon (points in order, any winding)."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.rect(int(xs[j]), y, int(xs[j + 1]) + 1, y + 1, c)

    # -- text ---------------------------------------------------------------
    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale if s else 0

    def text(self, x, y, s, scale, c, align='l'):
        s = s.upper()
        if align == 'c':
            x -= self.text_w(s, scale) // 2
        elif align == 'r':
            x -= self.text_w(s, scale)
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT['?'])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale,
                                  cx + (col + 1) * scale,
                                  y + (row + 1) * scale, c)
            cx += 6 * scale
        return cx

    def para(self, x, y, s, scale, c, maxw, gap=4):
        """Word-wrapped paragraph; returns the y just below the last line."""
        words = s.upper().split(' ')
        lines = []
        cur = ''
        for wd in words:
            trial = wd if not cur else cur + ' ' + wd
            if self.text_w(trial, scale) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        for ln in lines:
            self.text(x, y, ln, scale, c)
            y += 7 * scale + gap
        return y


def png_bytes(cv):
    """Encode the canvas as a PNG (filter 0 on every scanline)."""
    raw = b''.join(
        b'\x00' + bytes(cv.buf[y * W * 3:(y + 1) * W * 3])
        for y in range(H))

    def chunk(tag, data):
        return (struct.pack('>I', len(data)) + tag + data +
                struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) +
            chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


# --- illustration helpers --------------------------------------------------
def sky_bands(cv, x0, y0, x1, y1, top, bottom, n=5):
    """Vertical gradient made of flat bands (keeps the PNG small)."""
    for i in range(n):
        t = i / (n - 1) if n > 1 else 0
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        ya = y0 + (y1 - y0) * i // n
        yb = y0 + (y1 - y0) * (i + 1) // n
        cv.rect(x0, ya, x1, yb, c)


def burst(cv, cx, cy, r, core=RED2, mid=ORANGE, outer=YELLOW):
    """A flat explosion starburst: three nested spiky stars."""
    for rad, col in ((r, outer), (int(r * 0.72), mid), (int(r * 0.45), core)):
        pts = []
        spikes = 12
        for i in range(spikes * 2):
            ang = math.pi * i / spikes
            rr = rad if i % 2 == 0 else rad * 0.48
            pts.append((int(cx + rr * 0.94 * math.cos(ang)),
                        int(cy + rr * math.sin(ang))))
        cv.poly(pts, col)


def check_mark(cv, x, y, s, c):
    """A bold tick: short stroke down-right, long stroke up-right."""
    cv.thick_line(x, y + s // 2, x + s // 3, y + s, c, 4)
    cv.thick_line(x + s // 3, y + s, x + s, y, c, 4)


def ballot_box(cv, x, y, w, h, body, lid=None):
    """A ballot box with a paper ballot sticking out of its slot."""
    lid = lid or body
    cv.rect(x, y, x + w, y + h, body)
    cv.rect(x - 6, y - 10, x + w + 6, y + 2, lid)
    cv.rect(x + w // 4, y - 8, x + 3 * w // 4, y - 4, INK)
    cv.rect(x + w // 4 + 4, y - 52, x + 3 * w // 4 - 4, y - 8, WHITE)
    cv.frame(x + w // 4 + 4, y - 52, x + 3 * w // 4 - 4, y - 8, INK, 2)
    check_mark(cv, x + w // 4 + 12, y - 46, 22, (28, 140, 60))


def schoolhouse(cv, x, y, w, h, wall=CREAM, roof=RED):
    """A small school building: walls, gable roof, door, two windows."""
    cv.poly([(x - 8, y), (x + w // 2, y - h // 2),
             (x + w + 8, y), (x + w + 8, y + 6), (x - 8, y + 6)], roof)
    cv.rect(x, y, x + w, y + h, wall)
    cv.frame(x, y, x + w, y + h, INK, 2)
    cv.rect(x + w // 2 - 10, y + h - 34, x + w // 2 + 10, y + h, (96, 60, 32))
    cv.rect(x + 10, y + 14, x + 30, y + 34, SKY)
    cv.rect(x + w - 30, y + 14, x + w - 10, y + 34, SKY)
    cv.frame(x + 10, y + 14, x + 30, y + 34, INK, 2)
    cv.frame(x + w - 30, y + 14, x + w - 10, y + 34, INK, 2)


def hall(cv, x, y, w, h, wall=(222, 200, 160), roof=(120, 72, 44)):
    """A village hall with a pitched roof and arched windows."""
    cv.poly([(x - 8, y), (x + w // 2, y - h // 2),
             (x + w + 8, y), (x + w + 8, y + 6), (x - 8, y + 6)], roof)
    cv.rect(x, y, x + w, y + h, wall)
    cv.frame(x, y, x + w, y + h, INK, 2)
    for wx in (x + 16, x + w // 2 - 10, x + w - 36):
        cv.rect(wx, y + 16, wx + 20, y + 48, NAVY2)
        cv.frame(wx, y + 16, wx + 20, y + 48, INK, 2)


def drone(cv, cx, cy, s, c=INK):
    """A quadcopter drone seen from below, rotors spinning."""
    cv.rect(cx - s // 2, cy - s // 4, cx + s // 2, cy + s // 4, c)
    cv.circle(cx, cy, s // 4, c)
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        ax, ay = cx + dx * s, cy + dy * s // 2
        cv.thick_line(cx, cy, ax, ay, c, 3)
        cv.ellipse(ax, ay, s // 2, s // 6, GREY)
        cv.ellipse(ax, ay, s // 6, s // 2, GREY)


def skyline(cv, x0, y0, x1, y1, c):
    """A dark city skyline of varied blocks along the bottom of a panel."""
    blocks = [(0, 34), (26, 52), (58, 40), (86, 66), (118, 46),
              (150, 58), (182, 38), (214, 62), (246, 44), (278, 54)]
    for dx, bh in blocks:
        bx = x0 + dx
        if bx + 24 > x1:
            break
        cv.rect(bx, y1 - bh, bx + 24, y1, c)
        for wy in range(y1 - bh + 8, y1 - 8, 14):
            cv.rect(bx + 5, wy, bx + 9, wy + 6, GOLD2)
            cv.rect(bx + 14, wy, bx + 18, wy + 6, GOLD2)


def shopping_bag(cv, x, y, w, h, body=RED2):
    """A shopping bag with handles."""
    cv.poly([(x + 6, y), (x + w - 6, y), (x + w, y + h),
             (x, y + h)], body)
    cv.frame(x + 6, y, x + w - 6, y + h, INK, 2)
    cv.thick_line(x + w // 3, y, x + w // 3, y - 16, INK, 3)
    cv.thick_line(x + 2 * w // 3, y, x + 2 * w // 3, y - 16, INK, 3)
    cv.line(x + w // 3, y - 16, x + w // 2, y - 26, INK)
    cv.line(x + w // 2, y - 26, x + 2 * w // 3, y - 16, INK)


def crack(cv, x0, y0, pts, c=INK):
    """A jagged ground crack through a list of relative offsets."""
    px, py = x0, y0
    for dx, dy in pts:
        cv.thick_line(px, py, px + dx, py + dy, c, 3)
        px, py = px + dx, py + dy


def seismo(cv, x0, y0, x1, y1, c=RED):
    """A seismograph zig-zag across a white strip."""
    cv.rect(x0, y0, x1, y1, WHITE)
    cv.frame(x0, y0, x1, y1, INK, 2)
    mid = (y0 + y1) // 2
    amp = (y1 - y0) // 2 - 3
    pts = [(x0 + 4, mid)]
    for i, xx in enumerate(range(x0 + 18, x1 - 4, 14)):
        pts.append((xx, mid + amp if i % 2 == 0 else mid - amp))
    pts.append((x1 - 4, mid))
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        cv.line(ax, ay, bx, by, c)


# --- the front page --------------------------------------------------------
def draw_masthead(cv):
    cv.rect(0, 0, W, 116, NAVY)
    cv.rect(0, 116, W, 122, RED)
    cv.text(W // 2, 14, 'THE WORLD IN ONE DAY', 6, WHITE, 'c')
    cv.text(W // 2, 68, 'SUNDAY, 29 NOVEMBER 2026', 4, GOLD2, 'c')


def draw_lead(cv):
    """Spain votes: full-width lead story with a flag and ballot box."""
    x0, y0, x1, y1 = 12, 128, 1012, 424
    cv.rect(x0, y0, x1, y1, PAPER)
    cv.frame(x0, y0, x1, y1, INK, 3)
    # illustration: Spanish flag behind a ballot box
    ix0, iy0, ix1, iy1 = 16, 132, 470, 420
    sky_bands(cv, ix0, iy0, ix1, iy1, SKY, SKY3)
    cv.rect(ix0, iy0 + 18, ix1, iy0 + 54, RED2)
    cv.rect(ix0, iy0 + 54, ix1, iy0 + 126, GOLD)
    cv.rect(ix0, iy0 + 126, ix1, iy0 + 162, RED2)
    cv.rect(ix0, iy1 - 22, ix1, iy1, GREEN2)
    ballot_box(cv, 196, 300, 150, 96, NAVY2, NAVY)
    cv.circle(430, 158, 22, GOLD2)
    cv.circle(430, 158, 16, GOLD)
    # text column
    tx = 490
    cv.text(tx, 142, 'SPAIN - ELECTION DAY', 2, RED)
    cv.text(tx, 170, 'SPAIN VOTES', 6, INK)
    cv.rect(tx, 226, tx + 210, 232, GOLD)
    y = cv.para(tx, 244, "SNAP ELECTION: FEIJOO'S PP LEADS THE POLLS - "
                         'AND MAY NEED VOX TO GOVERN', 2, INK, 500)
    y = cv.para(tx, y + 10, '38.7M VOTERS - 350 SEATS - POLLS 09:00-20:00 CET',
                2, NAVY2, 500)


def panel(cv, x, y, w, h, art, headline, caption):
    """One story panel: illustration on top, headline, one-line caption."""
    cv.rect(x, y, x + w, y + h, PAPER)
    cv.frame(x, y, x + w, y + h, INK, 2)
    art(cv, x + 2, y + 2, x + w - 2, y + 132)
    hy = y + 140
    hy = cv.para(x + 10, hy, headline, 4, INK, w - 20, gap=2)
    cv.para(x + 10, hy + 4, caption, 2, (52, 56, 70), w - 20, gap=3)


def art_afghanistan(cv, x0, y0, x1, y1):
    sky_bands(cv, x0, y0, x1, y1, SKY, SKY3)
    cv.rect(x0, y1 - 24, x1, y1, GREEN)
    schoolhouse(cv, x0 + 34, y0 + 62, 110, 44)
    burst(cv, x0 + 248, y0 + 52, 44)
    cv.circle(x0 + 216, y0 + 26, 12, GREY)
    cv.circle(x0 + 238, y0 + 18, 16, GREY)
    cv.circle(x0 + 262, y0 + 26, 11, GREY)


def art_myanmar(cv, x0, y0, x1, y1):
    sky_bands(cv, x0, y0, x1, y1, DUSK, DUSK2)
    cv.rect(x0, y1 - 24, x1, y1, GREEN2)
    hall(cv, x0 + 30, y0 + 66, 130, 40)
    burst(cv, x0 + 248, y0 + 50, 46)
    cv.circle(x0 + 210, y0 + 24, 12, GREY2)
    cv.circle(x0 + 234, y0 + 16, 15, GREY2)
    # two interlocked wedding rings at the foot of the hall
    cv.ring(x0 + 216, y0 + 108, 13, GOLD, 4)
    cv.ring(x0 + 240, y0 + 108, 13, GOLD, 4)


def art_ukraine(cv, x0, y0, x1, y1):
    cv.rect(x0, y0, x1, y1, NIGHT)
    for sx, sy in ((30, 18), (70, 34), (120, 14), (180, 28), (230, 16),
                   (280, 36), (310, 20), (95, 44), (155, 40), (255, 44)):
        cv.rect(x0 + sx, y0 + sy, x0 + sx + 3, y0 + sy + 3, WHITE)
    skyline(cv, x0, y0, x1, y1, (8, 12, 28))
    burst(cv, x0 + 82, y0 + 42, 26)
    cv.circle(x0 + 150, y0 + 58, 4, ORANGE)
    cv.circle(x0 + 168, y0 + 50, 4, ORANGE)
    cv.circle(x0 + 186, y0 + 42, 4, ORANGE)
    drone(cv, x0 + 232, y0 + 52, 34, (200, 206, 220))


def art_taiwan(cv, x0, y0, x1, y1):
    sky_bands(cv, x0, y0, x1, y1, SKY2, SKY3)
    cv.rect(x0, y1 - 22, x1, y1, GREEN)
    ballot_box(cv, x0 + 66, y0 + 76, 120, 44, TEAL, (12, 92, 88))
    cv.circle(x0 + 262, y0 + 46, 32, GOLD)
    cv.circle(x0 + 262, y0 + 46, 26, GOLD2)
    cv.text(x0 + 262, y0 + 32, '62%', 2, INK, 'c')


def art_blackfriday(cv, x0, y0, x1, y1):
    sky_bands(cv, x0, y0, x1, y1, DUSK2, SKY3)
    cv.rect(x0, y1 - 22, x1, y1, (196, 164, 120))
    shopping_bag(cv, x0 + 96, y0 + 46, 120, 74, RED2)
    cv.text(x0 + 156, y0 + 78, '$13.1BN', 2, GOLD2, 'c')
    shopping_bag(cv, x0 + 228, y0 + 72, 64, 48, NAVY2)
    cv.rect(x0 + 52, y0 + 88, x0 + 84, y0 + 104, WHITE)
    cv.frame(x0 + 52, y0 + 88, x0 + 84, y0 + 104, INK, 2)
    cv.text(x0 + 68, y0 + 91, '-11%', 1, RED, 'c')


def art_quake(cv, x0, y0, x1, y1):
    sky_bands(cv, x0, y0, x1, y1, SKY, SKY3)
    seismo(cv, x0 + 16, y0 + 12, x1 - 16, y0 + 42)
    cv.rect(x0, y1 - 26, x1, y1, (150, 140, 118))
    # two tower blocks leaning as the ground shakes
    cv.poly([(x0 + 60, y1 - 26), (x0 + 66, y0 + 62), (x0 + 116, y0 + 56),
             (x0 + 110, y1 - 26)], NAVY2)
    cv.poly([(x0 + 190, y1 - 26), (x0 + 184, y0 + 70), (x0 + 234, y0 + 76),
             (x0 + 240, y1 - 26)], GREY2)
    for wy in range(y0 + 76, y1 - 34, 16):
        cv.rect(x0 + 72, wy, x0 + 80, wy + 7, GOLD2)
        cv.rect(x0 + 92, wy, x0 + 100, wy + 7, GOLD2)
    crack(cv, x0 + 130, y1 - 26,
          [(14, -8), (10, 6), (16, -10), (12, 8), (18, -6), (14, 10)])


def draw_footer(cv):
    cv.rect(0, 968, W, H, NAVY)
    cv.text(W // 2, 990, "29 NOVEMBER 2026 - THE WORLD'S NEWS IN ONE IMAGE",
            2, WHITE, 'c')


def draw_page():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    row2 = [
        (art_afghanistan, 'SCHOOL BLAST KILLS 10',
         'EXPLOSION BESIDE A SCHOOL IN ASADABAD - 10 KILLED, 110 HURT, '
         'MOSTLY CHILDREN'),
        (art_myanmar, 'WEDDING HIT IN MYANMAR',
         'AIR STRIKE HITS A WEDDING VENUE IN MOE BYE - AT LEAST 21 KILLED'),
        (art_ukraine, 'DRONE WAR OVER UKRAINE',
         'RUSSIA CLAIMS 1,246 DRONES DOWNED - 10 KILLED IN UKRAINE'),
    ]
    row3 = [
        (art_taiwan, 'TAIWAN VOTES KMT',
         'KMT WINS 11 OF 22 LOCAL RACES - NUCLEAR VOTE PASSES AT 62%'),
        (art_blackfriday, 'BLACK FRIDAY RECORD',
         'US ONLINE SALES HIT A RECORD $13.1BN, UP 11% ON LAST YEAR'),
        (art_quake, 'QUAKE SHAKES LA',
         'MAGNITUDE 5.0 OFF MANHATTAN BEACH - NO MAJOR DAMAGE'),
    ]
    for i, (art, head, cap) in enumerate(row2):
        panel(cv, 12 + i * 336, 436, 328, 256, art, head, cap)
    for i, (art, head, cap) in enumerate(row3):
        panel(cv, 12 + i * 336, 704, 328, 256, art, head, cap)
    draw_footer(cv)
    return cv


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(draw_page())
    path = os.path.join(out_dir, 'entry.png')
    with open(path, 'wb') as f:
        f.write(data)
    print('wrote %s (%d bytes, %dx%d)' % (path, len(data), W, H))


if __name__ == '__main__':
    main()
