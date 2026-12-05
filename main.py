#!/usr/bin/env python3
"""The World in One Page - Sunday, 6 December 2026.

Renders a single-page PNG (1024x1280) summarising the day's world news.
Pure Python 3 standard library only: no network access, no external files,
no fonts, no randomness. Running `python3 main.py` twice produces a
byte-identical `news.png`.

Stories were verified against reporting published 5-6 December 2026
(Associated Press, Reuters, NBC News, CBS News, France 24, South China
Morning Post, The Japan Times, The Guardian).
"""

import struct
import zlib

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits ('#' = ink, '.' = blank).
# ---------------------------------------------------------------------------

_FONT = {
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
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01110", "10001", "10001", "01110", "10000", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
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
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}

_BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


def glyph(ch):
    return _FONT.get(ch, _BLANK)


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines fitting max_width px."""
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# ---------------------------------------------------------------------------
# Canvas + PNG encoder (RGB, 8-bit, stdlib only)
# ---------------------------------------------------------------------------

class Canvas:
    def __init__(self, width, height, color):
        self.width = width
        self.height = height
        self.pixels = bytearray(color * width * height)

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        for yy in range(y0, y1):
            base = (yy * self.width + x0) * 3
            for xx in range(x0, x1):
                off = base + (xx - x0) * 3
                self.pixels[off:off + 3] = color

    def hline(self, x, y, w, color, thickness=1):
        self.rect(x, y, w, thickness, color)

    def draw_text(self, x, y, text, scale, color):
        cx = x
        for ch in text:
            rows = glyph(ch)
            for row_i, row in enumerate(rows):
                for col_i, bit in enumerate(row):
                    if bit == '1':
                        self.rect(cx + col_i * scale, y + row_i * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def draw_text_centered(self, cx, y, text, scale, color):
        x = cx - text_width(text, scale) // 2
        return self.draw_text(x, y, text, scale, color)

    def write_png(self, path):
        raw = bytearray()
        stride = self.width * 3
        for yy in range(self.height):
            raw.append(0)  # filter: none
            start = yy * stride
            raw.extend(self.pixels[start:start + stride])
        compressed = zlib.compress(bytes(raw), 9)

        def chunk(kind, data):
            out = struct.pack(">I", len(data)) + kind + data
            out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
            return out

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", self.width, self.height,
                                          8, 2, 0, 0, 0))
        png += chunk(b"IDAT", compressed)
        png += chunk(b"IEND", b"")
        with open(path, "wb") as fh:
            fh.write(png)


# ---------------------------------------------------------------------------
# Palette + content
# ---------------------------------------------------------------------------

PAPER = bytes((253, 246, 227))
INK = bytes((26, 26, 26))
GREY = bytes((110, 110, 105))
RED = bytes((178, 34, 34))
WHITE = bytes((255, 255, 255))
RULE = bytes((26, 26, 26))

TAG_COLORS = {
    "VOTE": bytes((27, 94, 32)),
    "GULF": bytes((13, 71, 161)),
    "CHINA": bytes((178, 34, 34)),
    "USA": bytes((74, 20, 140)),
    "COURT": bytes((121, 85, 0)),
    "TECH": bytes((0, 96, 100)),
}

MASTHEAD = "THE WORLD IN ONE PAGE"
DATE_LINE = "SUNDAY, 6 DECEMBER 2026  -  THE DAY'S WORLD NEWS, SUMMED UP"

STORIES = [
    {
        "tag": "VOTE",
        "headline": "Gambia votes as Barrow seeks a third term",
        "body": ("Gambians cast ballots on Saturday in a presidential election, "
                 "dropping glass marbles into drums in the country's unique "
                 "voting system. President Adama Barrow, in power since 2017, "
                 "seeks a third five-year term against six challengers, with "
                 "results expected on Sunday."),
        "source": "France 24 / AP / Reuters",
    },
    {
        "tag": "GULF",
        "headline": "US F-16 down near Hormuz; pilot rescued",
        "body": ("A US Air Force F-16 went down near the Strait of Hormuz on "
                 "Friday and its pilot was rescued in good condition by an "
                 "unmanned US drone boat. US Central Command says the cause is "
                 "under investigation; claims about what brought it down "
                 "remain disputed."),
        "source": "NBC News / CBS News / Reuters",
    },
    {
        "tag": "CHINA",
        "headline": "Tunnel truck fire in Fujian kills 26",
        "body": ("A fire that began on a semi-trailer truck inside the Jikeng "
                 "tunnel in Fujian province, eastern China, killed 26 people "
                 "trapped inside, state media reported. Rescue teams worked "
                 "through the smoke-filled tunnel after the blaze broke out."),
        "source": "South China Morning Post / Xinhua",
    },
    {
        "tag": "USA",
        "headline": "Trump picks Mike Waltz as press secretary",
        "body": ("President Donald Trump has chosen UN Ambassador Mike Waltz "
                 "as the next White House press secretary, starting on "
                 "1 January 2027. Waltz, a former national security adviser, "
                 "was added to a Signal chat with a journalist earlier this "
                 "year in the 'Signalgate' episode."),
        "source": "AP / The Daily Jagran",
    },
    {
        "tag": "COURT",
        "headline": "Ex-adviser Bolton jailed for six months",
        "body": ("Former US national security adviser John Bolton was "
                 "sentenced to six months in prison for mishandling "
                 "classified material. The sentence closes a case that has "
                 "shadowed the outspoken Trump critic for years."),
        "source": "The Japan Times / AP",
    },
    {
        "tag": "TECH",
        "headline": "Nvidia delays filing, flags weak controls",
        "body": ("Nvidia delayed its quarterly 10-Q filing and disclosed "
                 "material weaknesses in its financial controls, days after "
                 "chief executive Jensen Huang faced lawmakers on Capitol "
                 "Hill over chips said to have been smuggled to restricted "
                 "buyers."),
        "source": "Argus weekly recap / Senate Banking Committee",
    },
]

FOOTER = ("Sources: AP, Reuters, NBC News, CBS News, France 24, South China "
          "Morning Post, The Japan Times. Stories verified against reporting "
          "published 5-6 December 2026.")
FOOTER_2 = "Rendered by a Python 3 standard-library program - no network, no fonts, no images."


# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------

WIDTH = 1024
HEIGHT = 1280
MARGIN = 48
CONTENT_W = WIDTH - 2 * MARGIN


def render():
    cv = Canvas(WIDTH, HEIGHT, PAPER)

    # Masthead
    y = 44
    cv.draw_text_centered(WIDTH // 2, y, MASTHEAD, 6, RED)
    y += 6 * 7 + 18
    cv.draw_text_centered(WIDTH // 2, y, DATE_LINE, 2, INK)
    y += 14 + 16
    cv.hline(MARGIN, y, CONTENT_W, RULE, 4)
    y += 4 + 26

    # Stories
    for story in STORIES:
        tag = story["tag"]
        color = TAG_COLORS[tag]
        # Tag chip
        chip_w = text_width(tag, 2) + 20
        cv.rect(MARGIN, y, chip_w, 26, color)
        cv.draw_text(MARGIN + 10, y + 6, tag, 2, WHITE)
        # Headline to the right of the chip
        hx = MARGIN + chip_w + 16
        cv.draw_text(hx, y + 2, story["headline"], 3, INK)
        y += 26 + 12
        # Body
        for line in wrap_text(story["body"], CONTENT_W, 2):
            cv.draw_text(MARGIN, y, line, 2, INK)
            y += 14 + 6
        # Source line
        cv.draw_text(MARGIN, y, "Source: " + story["source"], 2, GREY)
        y += 14 + 10
        # Divider (thin, except after the last story)
        if story is not STORIES[-1]:
            cv.hline(MARGIN, y, CONTENT_W, GREY, 1)
            y += 1 + 20

    # Footer
    y += 6
    cv.hline(MARGIN, y, CONTENT_W, RULE, 4)
    y += 4 + 18
    for line in wrap_text(FOOTER, CONTENT_W, 2):
        cv.draw_text(MARGIN, y, line, 2, GREY)
        y += 14 + 6
    for line in wrap_text(FOOTER_2, CONTENT_W, 2):
        cv.draw_text(MARGIN, y, line, 2, GREY)
        y += 14 + 6

    return cv


def main():
    cv = render()
    cv.write_png("news.png")
    print("Wrote news.png: %dx%d" % (WIDTH, HEIGHT))


if __name__ == "__main__":
    main()
