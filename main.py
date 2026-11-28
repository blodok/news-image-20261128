#!/usr/bin/env python3
"""The World Today -- Saturday, 28 November 2026.

A pure-stdlib Python 3.13 program that draws one newspaper front page
summarising the world news of Saturday 28 November 2026 and writes it to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png outside the grader).

No network, no third-party packages, no randomness, no clock: the same
bytes come out of every run. The PNG is encoded by hand with zlib and
struct, and all text is drawn with a small 5x7 bitmap font defined below.
"""

import os
import struct
import zlib

# ---------------------------------------------------------------------------
# PNG encoding (hand-rolled, stdlib only)
# ---------------------------------------------------------------------------

def _chunk(kind, data):
    out = kind + data
    return struct.pack(">I", len(data)) + out + struct.pack(">I", zlib.crc32(out) & 0xFFFFFFFF)


def encode_png(width, height, rgb_rows):
    """Encode RGB rows (each a bytes object of width*3) as a PNG."""
    raw = b"".join(b"\x00" + row for row in rgb_rows)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(raw, 9))
    png += _chunk(b"IEND", b"")
    return png


# ---------------------------------------------------------------------------
# Canvas: a plain RGB pixel buffer with filled rectangles and text
# ---------------------------------------------------------------------------

class Canvas:
    def __init__(self, width, height, paper):
        self.width = width
        self.height = height
        self.pixels = bytearray(paper * (width * height))

    def rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = colour
        for yy in range(y0, y1):
            base = (yy * self.width + x0) * 3
            for xx in range(x0, x1):
                off = base + (xx - x0) * 3
                self.pixels[off] = r
                self.pixels[off + 1] = g
                self.pixels[off + 2] = b

    def hline(self, x, y, w, colour, thick=1):
        self.rect(x, y, w, thick, colour)

    def circle(self, cx, cy, radius, colour):
        for yy in range(cy - radius, cy + radius + 1):
            for xx in range(cx - radius, cx + radius + 1):
                dx = xx - cx
                dy = yy - cy
                if dx * dx + dy * dy <= radius * radius:
                    self.set_pixel(xx, yy, colour)

    def set_pixel(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            off = (y * self.width + x) * 3
            self.pixels[off] = colour[0]
            self.pixels[off + 1] = colour[1]
            self.pixels[off + 2] = colour[2]

    def rows(self):
        stride = self.width * 3
        return [bytes(self.pixels[i * stride:(i + 1) * stride]) for i in range(self.height)]


# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 strings of 5 characters ('1' = ink).
# Only capitals, digits and common punctuation are needed: all copy is set
# in capitals, newspaper style.
# ---------------------------------------------------------------------------

FONT = {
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
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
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
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "~": ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
}

BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


def text_width(text, scale):
    """Pixel width of text drawn at the given scale."""
    return len(text) * 6 * scale - scale


def draw_text(canvas, x, y, text, scale, colour):
    """Draw upper-case text; unknown glyphs render blank."""
    cx = x
    for ch in text.upper():
        glyph = FONT.get(ch, BLANK)
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    canvas.rect(cx + col * scale, y + row * scale, scale, scale, colour)
        cx += 6 * scale
    return cx


def draw_text_centred(canvas, cx, y, text, scale, colour):
    draw_text(canvas, cx - text_width(text, scale) // 2, y, text, scale, colour)


def wrap_text(text, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        line = words[0]
        for word in words[1:]:
            if len(line) + 1 + len(word) <= max_chars:
                line += " " + word
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines

# ---------------------------------------------------------------------------
# The day's news -- Saturday 28 November 2026, as reported that day
# (AP / Reuters / BBC and the day's wires).
# ---------------------------------------------------------------------------

PAPER = (247, 243, 234)   # warm newsprint
INK = (22, 22, 26)        # near-black
NAVY = (20, 33, 61)       # masthead band
NAVY_LIGHT = (38, 58, 94)
RED = (178, 34, 34)       # lead tag and rules
GOLD = (201, 162, 39)     # masthead rule
GREY = (90, 88, 82)       # secondary text
WHITE = (255, 255, 255)
TEAL = (14, 94, 90)       # story tags
RULE = (180, 172, 156)    # hairlines

LEAD = {
    "tag": "AFGHANISTAN",
    "headline": "BLAST BESIDE SCHOOL IN KUNAR KILLS SEVEN PUPILS",
    "body": "AN EXPLOSION AT A DEPOT HOLDING MINING EXPLOSIVES NEXT TO A MIDDLE "
            "SCHOOL IN ASADABAD KILLED SEVEN STUDENTS ON SATURDAY AND INJURED "
            "ABOUT 99 PEOPLE. OFFICIALS BLAME NEGLIGENCE AT THE DEPOT.",
}

STORIES = [
    {
        "tag": "UKRAINE",
        "headline": "RECORD DRONE NIGHT OVER RUSSIA AS KYIV OFFERS BLACK SEA CEASEFIRE",
        "body": "MOSCOW SAYS ITS DEFENCES SHOT DOWN 1,246 UKRAINIAN DRONES "
                "OVERNIGHT, A RECORD CLAIM. UKRAINE SAYS RUSSIA LAUNCHED 162 "
                "DRONES IN REPLY, AND HAS PROPOSED A CEASEFIRE AT SEA SO GRAIN "
                "CAN MOVE AGAIN.",
    },
    {
        "tag": "SAUDI ARABIA",
        "headline": "HOUTHI MISSILE AIMED AT RIYADH SHOT DOWN",
        "body": "SAUDI AIR DEFENCES INTERCEPTED A HOUTHI CRUISE MISSILE HEADED "
                "FOR THE CAPITAL ON SATURDAY, THE THIRD WEAPON FIRED AT THE "
                "KINGDOM IN 72 HOURS.",
    },
    {
        "tag": "GAZA",
        "headline": "ISRAELI STRIKE KILLS TWO MSF STAFF OUTSIDE GAZA CLINIC",
        "body": "THE ISRAELI ARMY SAYS IT CARRIED OUT THE STRIKE IN GAZA CITY "
                "LATE ON FRIDAY. SEVENTEEN OF THE MEDICAL CHARITY'S STAFF HAVE "
                "NOW BEEN KILLED IN GAZA.",
    },
    {
        "tag": "AUSTRALIA",
        "headline": "LIBERALS SWEEP VICTORIA, ENDING 12 YEARS OF LABOR RULE",
        "body": "PREMIER BEN CARROLL CONCEDED DEFEAT ON SATURDAY. LIBERAL LEADER "
                "JESS WILSON WILL BECOME THE STATE'S FIRST POPULARLY ELECTED "
                "WOMAN PREMIER.",
    },
    {
        "tag": "TAIWAN",
        "headline": "TAIWAN VOTES AS CHINA SENDS 33 WARPLANES",
        "body": "VOTERS CHOSE MAYORS AND COUNCILS IN 22 CITIES AND COUNTIES AND "
                "VOTED ON REVERSING THE NUCLEAR-FREE ENERGY POLICY, WHILE CHINA "
                "SENT WARPLANES AND WARSHIPS AROUND THE ISLAND.",
    },
]

ALSO = (
    "SPAIN VOTES IN A SNAP ELECTION ON SUNDAY, WITH THE "
    "CONSERVATIVES AHEAD IN THE POLLS - GERMANY PASSES A RECORD 556 BILLION "
    "EURO BUDGET FOR 2027 - KENYA CULT LEADER GUILTY OVER THE DEATHS OF 123 "
    "FOLLOWERS - UGANDA BEGINS AFRICA'S FIRST MRNA EBOLA VACCINE TRIAL - "
    "PERU HELICOPTER CRASH KILLS EIGHT"
)

NUMBERS = [
    ("1,246", "DRONES MOSCOW SAYS IT SHOT DOWN OVERNIGHT"),
    ("99", "PEOPLE HURT IN THE BLAST BESIDE THE KUNAR SCHOOL"),
    ("33", "CHINESE WARPLANES SENT AROUND TAIWAN"),
    ("556BN", "EUROS: GERMANY'S RECORD 2027 BUDGET"),
    ("123", "FOLLOWERS WHO STARVED IN THE KENYA CULT CASE"),
    ("17", "MSF STAFF NOW KILLED IN GAZA"),
]


def draw_globe(canvas, cx, cy, radius):
    """A small line globe for the masthead: circle, meridians, equator."""
    canvas.circle(cx, cy, radius, NAVY)
    for yy in range(cy - radius, cy + radius + 1):
        for xx in range(cx - radius, cx + radius + 1):
            dx = xx - cx
            dy = yy - cy
            if dx * dx + dy * dy <= radius * radius:
                canvas.set_pixel(xx, yy, PAPER)
    # outline and graticule
    for angle in range(360):
        import math
        rad = math.radians(angle)
        canvas.set_pixel(cx + int(radius * math.cos(rad)), cy + int(radius * math.sin(rad)), NAVY)
    for yy in range(cy - radius, cy + radius + 1):
        dy = yy - cy
        half = int((radius * radius - dy * dy) ** 0.5)
        canvas.set_pixel(cx - half, yy, NAVY)
        canvas.set_pixel(cx + half, yy, NAVY)
    canvas.hline(cx - radius, cy, 2 * radius, NAVY)
    for k in (-1, 1):
        for yy in range(cy - radius, cy + radius + 1):
            dy = yy - cy
            half = int((radius * radius - dy * dy) ** 0.5)
            ex = int(half * 0.55)
            canvas.set_pixel(cx + k * ex, yy, NAVY)


def draw_story(canvas, x, y, width, story, headline_scale=2, body_scale=1):
    """One story block: coloured tag, headline, body. Returns height used."""
    tag = story["tag"]
    tag_w = text_width(tag, 2) + 24
    canvas.rect(x, y, tag_w, 30, TEAL)
    draw_text(canvas, x + 12, y + 8, tag, 2, WHITE)
    y += 42
    chars = width // (6 * headline_scale)
    lines = wrap_text(story["headline"], chars)
    for line in lines:
        draw_text(canvas, x, y, line, headline_scale, INK)
        y += 7 * headline_scale + 4
    y += 4
    chars = width // (6 * body_scale)
    for line in wrap_text(story["body"], chars):
        draw_text(canvas, x, y, line, body_scale, GREY)
        y += 7 * body_scale + 3
    return y


def draw_numbers(canvas, x, y, width):
    """A 'day in numbers' strip: big figures with short labels, 3 per row."""
    cols = 3
    cell_w = width // cols
    row_y = y
    for i, (big, label) in enumerate(NUMBERS):
        col = i % cols
        row = i // cols
        cx = x + col * cell_w
        cy = row_y + row * 96
        if col:
            canvas.rect(cx - 16, cy + 4, 2, 84, RULE)
        draw_text(canvas, cx, cy, big, 3, RED)
        ly = cy + 30
        for line in wrap_text(label, (cell_w - 32) // 6):
            draw_text(canvas, cx, ly, line, 1, GREY)
            ly += 10
    return row_y + 2 * 96


def draw_page():
    """Draw the whole front page on a 1024x1024 canvas."""
    W, H = 1024, 1024
    c = Canvas(W, H, PAPER)
    margin = 44

    # ---- masthead band ----
    c.rect(0, 0, W, 168, NAVY)
    c.hline(0, 168, W, GOLD, 4)
    draw_globe(c, 92, 84, 52)
    draw_text_centred(c, W // 2 + 30, 34, "THE WORLD TODAY", 6, WHITE)
    draw_text_centred(c, W // 2 + 30, 92, "SATURDAY, 28 NOVEMBER 2026", 3, GOLD)
    draw_text_centred(c, W // 2 + 30, 128, "ONE DAY - ONE PAGE - THE WORLD'S NEWS", 2, (200, 208, 224))

    # ---- lead story ----
    y = 196
    tag_w = text_width(LEAD["tag"], 2) + 24
    c.rect(margin, y, tag_w, 30, RED)
    draw_text(c, margin + 12, y + 8, LEAD["tag"], 2, WHITE)
    y += 44
    chars = (W - 2 * margin) // (6 * 3)
    for line in wrap_text(LEAD["headline"], chars):
        draw_text(c, margin, y, line, 3, INK)
        y += 7 * 3 + 5
    y += 6
    chars = (W - 2 * margin) // (6 * 2)
    for line in wrap_text(LEAD["body"], chars):
        draw_text(c, margin, y, line, 2, GREY)
        y += 7 * 2 + 4
    y += 14
    c.hline(margin, y, W - 2 * margin, RULE, 2)
    y += 18

    # ---- two-column grid of four stories ----
    col_w = (W - 2 * margin - 32) // 2
    tops = []
    left_y = y
    right_y = y
    left_y = draw_story(c, margin, left_y, col_w, STORIES[0])
    left_y = draw_story(c, margin, left_y + 22, col_w, STORIES[2])
    right_y = draw_story(c, margin + col_w + 32, right_y, col_w, STORIES[1])
    right_y = draw_story(c, margin + col_w + 32, right_y + 22, col_w, STORIES[3])
    y = max(left_y, right_y) + 10
    c.hline(margin, y, W - 2 * margin, RULE, 2)
    y += 18

    # ---- Taiwan, full width ----
    y = draw_story(c, margin, y, W - 2 * margin, STORIES[4])
    y += 12
    c.hline(margin, y, W - 2 * margin, RULE, 2)
    y += 16

    # ---- the day in numbers ----
    y = draw_numbers(c, margin, y, W - 2 * margin)
    y += 8

    # ---- footer strip ----
    c.rect(0, y, W, H - y, NAVY)
    c.hline(0, y, W, GOLD, 3)
    fy = y + 16
    draw_text(c, margin, fy, "ALSO TODAY", 2, GOLD)
    fy += 34
    chars = (W - 2 * margin) // 6
    for line in wrap_text(ALSO, chars):
        draw_text(c, margin, fy, line, 1, (220, 224, 232))
        fy += 7 + 3
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    canvas = draw_page()
    png = encode_png(canvas.width, canvas.height, canvas.rows())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    if len(png) > 1048576:
        print("picture cap: entry.png is %d bytes (max 1048576)" % len(png), flush=True)
    if canvas.width > 1024 or canvas.height > 1024:
        print("picture cap: entry.png is %dx%d pixels (max 1024x1024)"
              % (canvas.width, canvas.height), flush=True)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(png), canvas.width, canvas.height))


if __name__ == "__main__":
    main()
