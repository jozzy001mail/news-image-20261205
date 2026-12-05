#!/usr/bin/env python3
"""news-image-20261205: draw a front-page image summing up the world news
of Saturday 5 December 2026. Pure Python standard library only: the PNG is
encoded by hand (zlib + struct) and every letter is drawn from a small
5x7 bitmap font defined below, so the program needs no Pillow, no fonts
on disk and no network. Running it twice writes byte-identical output.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (248, 244, 232)
INK = (25, 25, 25)
RED = (163, 22, 33)
NAVY = (22, 50, 79)
TEAL = (15, 118, 110)
GOLD = (146, 102, 12)
GREY = (90, 86, 76)
LIGHT = (233, 226, 208)
WHITE = (255, 255, 255)
SKY = (58, 110, 165)
SEA = (18, 92, 110)
ORANGE = (214, 96, 32)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is empty.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}

CHAR_W, CHAR_H = 5, 7


def text_width(text, scale):
    """Pixel width of text at the given scale (one blank column between)."""
    return len(text) * 6 * scale - scale if text else 0


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.px[base:base + (x1 - x0) * 3] = bytes(color) * (x1 - x0)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5)
            self.rect(cx - dx, yy, dx * 2 + 1, 1, color)

    def triangle(self, pts, color):
        """Fill a triangle by scanlines."""
        (x0, y0), (x1, y1), (x2, y2) = sorted(pts, key=lambda p: p[1])
        if y0 == y2:
            return
        def edge(xa, ya, xb, yb, y):
            return xa + (xb - xa) * (y - ya) / (yb - ya) if yb != ya else xa
        for y in range(y0, y2 + 1):
            if y < y1:
                xa, xb = edge(x0, y0, x1, y1, y), edge(x0, y0, x2, y2, y)
            else:
                xa, xb = edge(x1, y1, x2, y2, y), edge(x0, y0, x2, y2, y)
            lo, hi = sorted((int(round(xa)), int(round(xb))))
            self.rect(lo, y, hi - lo + 1, 1, color)

    def text(self, x, y, s, scale, color):
        s = s.upper()  # the bitmap font only carries capitals
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[' '])
            for row in range(CHAR_H):
                bits = glyph[row]
                for col in range(CHAR_W):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def block(self, x, y, max_w, lines, scale, color, leading=None):
        """Draw wrapped lines; returns the y just below the block."""
        lh = leading if leading is not None else 9 * scale
        for line in lines:
            self.text(x, y, line, scale, color)
            y += lh
        return y


def png_bytes(canvas):
    """Encode the canvas as a PNG (filter 0 on every row)."""
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ------------------------------------------------------------------- drawing
def draw(c):
    c.rect(0, 0, W, H, PAPER)

    # ---- masthead ----
    c.hline(28, 22, 968, INK, 4)
    c.text_center(512, 38, "THE WORLD TODAY", 6, INK)
    c.text_center(512, 86, "SATURDAY, 5 DECEMBER 2026", 3, RED)
    c.hline(28, 116, 968, RED, 4)

    # ---- lead story: F-16 down in the Gulf ----
    c.text(28, 138, "LEAD STORY  -  THE GULF", 2, RED)
    c.block(28, 166, 560, ["JET DOWN", "IN THE GULF"], 5, INK, leading=48)
    c.block(28, 268, 560,
            wrap_text("A US F-16 fighter jet went down near the "
                      "Strait of Hormuz. Its pilot ejected and was "
                      "rescued by a US drone boat.", 560, 2),
            2, INK, leading=20)
    c.text(28, 336, "PILOT 'IN GREAT SHAPE'", 2, NAVY)
    c.text(28, 358, "TRUMP CONFIRMS RESCUE", 2, NAVY)
    # rescue chip
    c.rect(28, 388, 300, 34, NAVY)
    c.text(44, 397, "1 PILOT RESCUED", 2, WHITE)

    # lead art: sky, sea, jet, rescue boat
    ax, ay, aw, ah = 620, 138, 376, 284
    c.rect(ax, ay, aw, 150, SKY)
    c.disc(ax + 300, ay + 42, 26, (255, 214, 120))          # sun
    c.rect(ax, ay + 150, aw, 134, SEA)                      # sea
    c.hline(ax, ay + 150, aw, WHITE, 3)
    # jet silhouette diving toward the sea
    c.triangle([(ax + 40, ay + 60), (ax + 190, ay + 118),
                (ax + 70, ay + 96)], INK)
    c.triangle([(ax + 120, ay + 84), (ax + 210, ay + 70),
                (ax + 150, ay + 104)], INK)
    c.rect(ax + 60, ay + 88, 150, 6, INK)
    # smoke trail
    for i, (sx, sy) in enumerate([(250, 92), (268, 100), (286, 110),
                                  (304, 122), (320, 134)]):
        c.disc(ax + sx, ay + sy, 7 + i, (200, 200, 200))
    # rescue boat
    c.rect(ax + 210, ay + 196, 130, 26, WHITE)
    c.triangle([(ax + 210, ay + 196), (ax + 340, ay + 196),
                (ax + 320, ay + 222)], WHITE)
    c.rect(ax + 236, ay + 172, 8, 24, INK)
    c.rect(ax + 244, ay + 176, 44, 18, ORANGE)
    c.hline(ax + 240, ay + 246, 70, WHITE, 2)  # waves
    c.hline(ax + 210, ay + 264, 50, WHITE, 2)
    c.text(ax + 12, ay + 252, "STRAIT OF HORMUZ", 2, WHITE)
    c.hline(28, 436, 968, INK, 3)

    # ---- four supporting stories, 2 x 2 ----
    cards = [
        (NAVY, "WASHINGTON", "WALTZ TAKES THE PODIUM",
         "Trump names UN envoy Mike Waltz as White House press "
         "secretary. He starts on 1 January 2027."),
        (RED, "PAKISTAN", "HOSTAGES AT THE COPPER MINE",
         "Militants storm Barrick's Reko Diq site in Balochistan. "
         "Several killed, 20+ workers held hostage."),
        (TEAL, "SPACE", "SHOTS FIRED FROM ORBIT",
         "China tried to down a missile launched from Earth "
         "with a satellite weapon, Reuters reports."),
        (GOLD, "TECH", "'I DO NOT RECALL' 138 TIMES",
         "House panel releases the 253-page transcript of Nvidia "
         "chief Jensen Huang's closed-door testimony."),
    ]
    cw, ch, gx, gy = 474, 152, 20, 16
    for i, (accent, kicker, head, body) in enumerate(cards):
        x = 28 + (i % 2) * (cw + gx)
        y = 456 + (i // 2) * (ch + gy)
        c.rect(x, y, cw, ch, WHITE)
        c.rect(x, y, 8, ch, accent)
        c.text(x + 24, y + 14, kicker, 2, accent)
        c.block(x + 24, y + 40, cw - 40,
                wrap_text(head, cw - 40, 3), 3, INK, leading=30)
        c.block(x + 24, y + 98, cw - 40,
                wrap_text(body, cw - 40, 2), 2, GREY, leading=17)

    c.hline(28, 792, 968, INK, 3)

    # ---- also today: three big numbers ----
    c.text(28, 806, "ALSO TODAY", 2, RED)
    facts = [
        ("64", "KILLED IN PAPUA RIOTS", "Two days of unrest displace "
         "thousands."),
        ("23", "DEAD OFF TUNISIA", "Migrant boat sinks; four of the dead "
         "are children."),
        ("6 MO", "BOLTON JAILED", "Ex-adviser gets six months over "
         "classified files."),
    ]
    fw = 316
    for i, (num, head, body) in enumerate(facts):
        x = 28 + i * (fw + 10)
        c.text(x, 830, num, 4, RED)
        c.block(x, 866, fw - 8, wrap_text(head, fw - 8, 2), 2, INK,
                leading=18)
        c.block(x, 886, fw - 8, wrap_text(body, fw - 8, 2), 2, GREY,
                leading=16)

    # ---- sport strip + footer ----
    c.hline(28, 934, 968, INK, 2)
    c.text(28, 946, "SPORT", 2, RED)
    c.block(120, 946, 876,
            wrap_text("PREMIER LEAGUE: ARSENAL 1-1 BRENTFORD, LEAD CUT TO "
                      "4 PTS. MAN CITY 2-0 LEEDS. LIVERPOOL 2-1 "
                      "SUNDERLAND. NEWCASTLE 2-1 MAN UTD.", 876, 2),
            2, INK, leading=18)
    c.hline(28, 988, 968, GREY, 1)
    c.text_center(512, 998, "COMPILED FROM REUTERS, WION AND BUSINESS "
                  "STANDARD WIRES", 1, GREY)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    c = Canvas(W, H, PAPER)
    draw(c)
    data = png_bytes(c)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
