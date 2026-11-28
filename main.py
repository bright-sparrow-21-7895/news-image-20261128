"""Saturday 28 November 2026, summed up in one picture.
Five stories first reported that day — Kunar, Taiwan, Ukraine,
Victoria and Kenya — laid out as a clean editorial infographic
and drawn to /output/entry.png. Pillow renders it when available;
a small standard-library renderer draws the same layout with a
built-in bitmap font when it is not.
"""

import binascii
import math
import os
import struct
import zlib

W = 1024
H = 1024
OUT_DIR = "/output"
OUT = "/output/entry.png"

PAPER = (250, 247, 242)
INK = (20, 28, 45)
NAVY = (20, 33, 61)
GOLD = (196, 154, 63)
MUTED = (90, 96, 110)
DIVIDER = (214, 209, 199)
KICKER = (176, 190, 214)
WHITE = (255, 255, 255)

HEADER_H = 168
ROW_H = 164
MARGIN = 48
CHIP = 88

# Five stories, each first reported on Saturday 28 November 2026.
STORIES = [
    {
        "tag": "AFGHANISTAN",
        "color": (192, 57, 43),
        "headline": "Blast beside a school kills 10 in Kunar",
        "detail": "An explosives depot blast beside a school in Kunar "
        "kills 10, most of them students, and wounds about 110.",
    },
    {
        "tag": "TAIWAN",
        "color": (31, 111, 139),
        "headline": "Taiwan votes; China circles the island",
        "detail": "Kuomintang holds Taipei and New Taipei; a referendum "
        "asks on nuclear power. China sends 33 warplanes and 8 warships "
        "around the island.",
    },
    {
        "tag": "UKRAINE",
        "color": (214, 137, 16),
        "headline": "Russia claims record drone shoot-down",
        "detail": "Russia claims a record 1,246 drones downed "
        "overnight; nine killed in Ukraine. Kyiv proposes a Black Sea "
        "ceasefire.",
    },
    {
        "tag": "AUSTRALIA",
        "color": (46, 125, 50),
        "headline": "Conservatives win landslide in Victoria",
        "detail": "The Conservatives win a landslide in the Victoria "
        "state election, ending 12 years of Labor government.",
    },
    {
        "tag": "KENYA",
        "color": (108, 52, 131),
        "headline": "Cult leader convicted over 123 deaths",
        "detail": "Doomsday cult leader Paul Mackenzie is convicted of "
        "the manslaughter of 123 of his followers.",
    },
]

FOOTER = "All five stories first reported on Saturday 28 November 2026"

LIBERATION = "/usr/share/fonts/truetype/liberation"
DEJAVU = "/usr/share/fonts/truetype/dejavu"


def pick_font(bold):
    """Find a usable TrueType font, Liberation first, DejaVu next."""
    name = "LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf"
    for folder in (LIBERATION, DEJAVU):
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            return path
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    path = os.path.join(DEJAVU, name)
    if os.path.isfile(path):
        return path
    return None


def wrap_text(draw, text, font, max_width):
    """Greedy word wrap measured with Pillow; returns a list of lines."""
    lines = []
    current = ""
    for word in text.split(" "):
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_pillow():
    """Draw the poster with Pillow and Liberation fonts, then save it."""
    from PIL import Image, ImageDraw, ImageFont

    bold_path = pick_font(True)
    regular_path = pick_font(False)
    if bold_path is None or regular_path is None:
        raise RuntimeError("no TrueType font found")

    kicker_font = ImageFont.truetype(bold_path, 28)
    date_font = ImageFont.truetype(bold_path, 72)
    tag_font = ImageFont.truetype(bold_path, 23)
    head_font = ImageFont.truetype(bold_path, 33)
    detail_font = ImageFont.truetype(regular_path, 24)
    number_font = ImageFont.truetype(bold_path, 44)
    foot_font = ImageFont.truetype(regular_path, 18)

    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Navy header naming the day, with a gold rule underneath.
    draw.rectangle([0, 0, W, HEADER_H], fill=NAVY)
    draw.text((MARGIN, 24), "WORLD NEWS  \u00b7  SATURDAY",
              font=kicker_font, fill=KICKER)
    draw.text((MARGIN, 58), "28 NOVEMBER 2026",
              font=date_font, fill=WHITE)
    draw.rectangle([MARGIN, 148, 240, 154], fill=GOLD)

    text_x = MARGIN + CHIP + 22
    text_w = W - MARGIN - text_x
    for i, story in enumerate(STORIES):
        y = HEADER_H + i * ROW_H
        if i > 0:
            draw.line([MARGIN, y, W - MARGIN, y], fill=DIVIDER, width=2)
        chip_y = y + 24
        draw.rounded_rectangle(
            [MARGIN, chip_y, MARGIN + CHIP, chip_y + CHIP],
            radius=14, fill=story["color"],
        )
        digit = str(i + 1)
        tw = draw.textlength(digit, font=number_font)
        draw.text(
            (MARGIN + (CHIP - tw) / 2, chip_y + 18),
            digit, font=number_font, fill=WHITE,
        )
        draw.text((text_x, y + 16), story["tag"],
                  font=tag_font, fill=story["color"])
        draw.text((text_x, y + 48), story["headline"],
                  font=head_font, fill=INK)
        lines = wrap_text(draw, story["detail"], detail_font, text_w)
        line_y = y + 96
        for line in lines[:2]:
            draw.text((text_x, line_y), line, font=detail_font, fill=MUTED)
            line_y += 31

    draw.text((MARGIN, 996), FOOTER, font=foot_font, fill=MUTED)

    os.makedirs(OUT_DIR, exist_ok=True)
    img.save(OUT, format="PNG")
    size = os.path.getsize(OUT)
    print(f"entry.png written by Pillow: {W}x{H}, {size} bytes")
    if size > 1_048_576:
        raise RuntimeError(f"entry.png is {size} bytes, over the 1 MiB limit")


# --- Standard-library fallback: same layout, 5x7 bitmap letters. ---

LETTERS = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "\u00b7": (".....", ".....", ".##..", ".##..", ".....", ".....", "....."),
}

FALLBACK_STORIES = [
    ("AFGHANISTAN",
     "BLAST BESIDE A SCHOOL KILLS 10 IN KUNAR",
     "AN EXPLOSIVES DEPOT BLAST BESIDE A SCHOOL IN KUNAR KILLS 10, MOST OF "
     "THEM STUDENTS, AND WOUNDS ABOUT 110."),
    ("TAIWAN",
     "TAIWAN VOTES; CHINA CIRCLES THE ISLAND",
     "KUOMINTANG HOLDS TAIPEI AND NEW TAIPEI; A REFERENDUM ASKS ON NUCLEAR "
     "POWER. CHINA SENDS 33 WARPLANES AND 8 WARSHIPS AROUND THE ISLAND."),
    ("UKRAINE",
     "RUSSIA CLAIMS RECORD DRONE SHOOT-DOWN",
     "RUSSIA CLAIMS A RECORD 1,246 DRONES DOWNED OVERNIGHT; NINE KILLED IN "
     "UKRAINE. KYIV PROPOSES A BLACK SEA CEASEFIRE."),
    ("AUSTRALIA",
     "CONSERVATIVES WIN LANDSLIDE IN VICTORIA",
     "THE CONSERVATIVES WIN A LANDSLIDE IN THE VICTORIA STATE ELECTION, "
     "ENDING 12 YEARS OF LABOR GOVERNMENT."),
    ("KENYA",
     "CULT LEADER CONVICTED OVER 123 DEATHS",
     "DOOMSDAY CULT LEADER PAUL MACKENZIE IS CONVICTED OF THE "
     "MANSLAUGHTER OF 123 OF HIS FOLLOWERS."),
]


class Bitmap:
    """A plain RGB canvas with rectangles, discs and bitmap text."""

    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        self.pixels = bytearray(background) * (width * height)

    def put(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            pos = (y * self.width + x) * 3
            self.pixels[pos:pos + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.height, y1)):
            for x in range(max(0, x0), min(self.width, x1)):
                self.put(x, y, color)

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            span = int(math.sqrt(r * r - dy * dy))
            self.rect(cx - span, cy + dy, cx + span + 1, cy + dy + 1, color)

    def text(self, x, y, s, color, scale):
        cursor = x
        for char in s.upper():
            glyph = LETTERS.get(char, LETTERS[" "])
            for row_i, row in enumerate(glyph):
                for col_i, cell in enumerate(row):
                    if cell == "#":
                        self.rect(
                            cursor + col_i * scale, y + row_i * scale,
                            cursor + (col_i + 1) * scale,
                            y + (row_i + 1) * scale, color,
                        )
            cursor += 6 * scale
        return cursor

    def wrap(self, s, scale, max_width):
        """Greedy wrap for the bitmap font, keeping at most 2 lines."""
        lines = []
        line = ""
        for word in s.split(" "):
            trial = (line + " " + word).strip()
            if len(trial) * 6 * scale <= max_width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
        return lines[:2]


def encode_png(canvas):
    """Encode the bitmap canvas as a PNG using only the standard library."""
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
        return out

    header = struct.pack(">IIBBBBB", canvas.width, canvas.height,
                         8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)
        raw += canvas.pixels[y * stride:(y + 1) * stride]
    body = b"\x89PNG\r\n\x1a\n"
    body += chunk(b"IHDR", header)
    body += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    body += chunk(b"IEND", b"")
    return body


def draw_fallback():
    """Render the same poster without Pillow or any font file."""
    cv = Bitmap(W, H, PAPER)
    cv.rect(0, 0, W, HEADER_H, NAVY)
    cv.text(MARGIN, 28, "WORLD NEWS  \u00b7  SATURDAY", KICKER, 3)
    cv.text(MARGIN, 62, "28 NOVEMBER 2026", WHITE, 6)
    cv.rect(MARGIN, 148, 240, 154, GOLD)
    text_x = MARGIN + CHIP + 22
    text_w = W - MARGIN - text_x
    for i, (tag, headline, detail) in enumerate(FALLBACK_STORIES):
        story = STORIES[i]
        y = HEADER_H + i * ROW_H
        if i > 0:
            cv.rect(MARGIN, y, W - MARGIN, y + 2, DIVIDER)
        chip_y = y + 24
        cv.rect(MARGIN, chip_y, MARGIN + CHIP, chip_y + CHIP, story["color"])
        cv.text(MARGIN + 32, chip_y + 26, str(i + 1), WHITE, 4)
        cv.text(text_x, y + 18, tag, story["color"], 2)
        cv.text(text_x, y + 50, headline, INK, 2)
        line_y = y + 96
        for line in cv.wrap(detail, 2, text_w):
            cv.text(text_x, line_y, line, MUTED, 2)
            line_y += 31
    cv.text(MARGIN, 996, FOOTER.upper(), MUTED, 1)
    os.makedirs(OUT_DIR, exist_ok=True)
    data = encode_png(cv)
    with open(OUT, "wb") as f:
        f.write(data)
    print(f"entry.png written by stdlib fallback: {W}x{H}, {len(data)} bytes")
    if len(data) > 1_048_576:
        raise RuntimeError("entry.png is over the 1 MiB limit")


def main():
    try:
        draw_pillow()
    except (ImportError, RuntimeError) as problem:
        print(f"Pillow path unavailable ({problem}); using stdlib fallback")
        draw_fallback()


if __name__ == "__main__":
    main()
