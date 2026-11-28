#!/usr/bin/env python3
"""Draw the news-image-20261128 broadsheet with PIL (stdlib + Pillow).

Renders a crimson broadsheet front page for Saturday 28 November 2026:
masthead with the date, one lead story, eight more stories in a 2x4 grid,
and a markets ticker. Deterministic output: no timestamps, no randomness.

Run:  python3 draw.py            (writes entry.png next to this script)
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MARGIN = 36

# --- palette: crimson broadsheet on cream paper ---------------------------
CRIMSON = (139, 26, 26)
CRIMSON_DARK = (104, 18, 18)
CRIMSON_SOFT = (122, 32, 32)
PAPER = (247, 242, 232)
PAPER_DIM = (238, 231, 216)
INK = (24, 22, 20)
GREY = (84, 78, 70)
GOLD = (198, 164, 96)
RULE = (196, 184, 164)

# --- font discovery (DejaVu ships with Ubuntu; fall back gracefully) ------
SERIF_BOLD_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
]
SERIF_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
]
SERIF_ITALIC_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
]
SANS_BOLD_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
SANS_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def load_font(candidates, size):
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def serif_bold(size):
    return load_font(SERIF_BOLD_CANDIDATES, size)


def serif(size):
    return load_font(SERIF_CANDIDATES, size)


def serif_italic(size):
    return load_font(SERIF_ITALIC_CANDIDATES, size)


def sans_bold(size):
    return load_font(SANS_BOLD_CANDIDATES, size)


def sans(size):
    return load_font(SANS_CANDIDATES, size)


# --- text helpers ----------------------------------------------------------
def wrap_text(draw, text, font, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(draw, x, y, text, font, fill, max_width, leading):
    lines = wrap_text(draw, text, font, max_width)
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def centered(draw, cx, y, text, font, fill):
    w = draw.textlength(text, font=font)
    draw.text((cx - w / 2, y), text, font=font, fill=fill)
    return y + font.size


def letter_spaced(draw, cx, y, text, font, fill, spacing=3):
    """Draw text with extra tracking, centred on cx."""
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += w + spacing
    return y + font.size


# --- the day's news: verified 28 November 2026 ----------------------------
LEAD = {
    "kicker": "KUNAR, AFGHANISTAN",
    "headline": "Blast beside Afghan school kills 10, wounds 110",
    "body": (
        "An explosion at a depot storing mining explosives beside a middle "
        "school in Asadabad killed 10 people \u2014 most of them students \u2014 "
        "and wounded about 110 on Saturday morning."
    ),
}

STORIES = [
    {
        "kicker": "UKRAINE \u00b7 WAR",
        "headline": "Russia claims record drone night; nine killed",
        "body": (
            "Moscow says its defences downed 1,246 Ukrainian drones "
            "overnight, a record claim, as Kyiv proposed a Black Sea "
            "ceasefire; nine were killed in Ukraine."
        ),
    },
    {
        "kicker": "TAIPEI, TAIWAN",
        "headline": "Taiwan votes as Chinese jets circle the island",
        "body": (
            "The opposition KMT held Taipei and New Taipei, and voters "
            "decided a nuclear-power referendum as China circled Taiwan."
        ),
    },
    {
        "kicker": "MELBOURNE, AUSTRALIA",
        "headline": "Victoria turns after 12 years of Labor",
        "body": (
            "The Liberal\u2013National Coalition won a landslide in Victoria\u2019s "
            "state election, ending 12 years of Labor government. Jess "
            "Wilson is set to become premier."
        ),
    },
    {
        "kicker": "MADRID, SPAIN",
        "headline": "Spain votes on Sunday; right leads the polls",
        "body": (
            "Spaniards vote in a snap general election on Sunday. Final "
            "polls put the conservative People\u2019s Party ahead of "
            "S\u00e1nchez\u2019s Socialists, with Vox third."
        ),
    },
    {
        "kicker": "MYANMAR \u00b7 CONFLICT",
        "headline": "Airstrike on wedding venue kills about 20",
        "body": (
            "An airstrike hit a wedding venue in a conflict area on "
            "Saturday. Witnesses said about 20 people died, including "
            "children."
        ),
    },
    {
        "kicker": "FALKLAND ISLANDS \u00b7 JUSTICE",
        "headline": "Tribunal rejects Argentina\u2019s bid to halt oil drilling",
        "body": (
            "The International Tribunal for the Law of the Sea rejected "
            "Argentina\u2019s request, voting 18\u20133 that it lacked "
            "jurisdiction over sovereignty."
        ),
    },
    {
        "kicker": "MALINDI, KENYA",
        "headline": "Cult leader guilty over 123 fasting deaths",
        "body": (
            "A Mombasa court found doomsday preacher Paul Mackenzie guilty "
            "of the manslaughter of 123 followers he told to fast to death "
            "in Shakahola forest."
        ),
    },
    {
        "kicker": "GULF OF OMAN \u00b7 IRAN",
        "headline": "US disables ship it says breached Iran blockade",
        "body": (
            "US Central Command said an aircraft struck the Palau-flagged "
            "Pacific Archer with precision munitions after warnings, "
            "disabling its propulsion."
        ),
    },
]

TICKER = (
    "MARKETS  \u00b7  S&P 500 +1.6%  \u00b7  Nasdaq +2.3%  \u00b7  "
    "Brent $90.84  \u00b7  Gold +3.8%  \u00b7  Stocks rebound"
)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # === masthead: crimson band, title + date =============================
    d.rectangle([0, 0, W, 132], fill=CRIMSON)
    d.rectangle([0, 132, W, 136], fill=GOLD)
    centered(d, W // 2, 14, "THE WORLD TODAY", serif_bold(54), (250, 244, 230))
    letter_spaced(
        d, W // 2, 82, "SATURDAY, 28 NOVEMBER 2026",
        sans_bold(24), (232, 205, 150), spacing=4,
    )

    # === deck: what this page is ==========================================
    y = 148
    centered(
        d, W // 2, y,
        "Nine stories from a single day \u2014 every event below happened,",
        serif_italic(20), INK,
    )
    centered(
        d, W // 2, y + 25,
        "or was first reported, on Saturday 28 November 2026.",
        serif_italic(20), INK,
    )
    d.line([MARGIN, 204, W - MARGIN, 204], fill=RULE, width=2)

    # === lead story =======================================================
    y = 216
    d.text((MARGIN, y), LEAD["kicker"], font=sans_bold(15), fill=CRIMSON)
    y += 21
    y = draw_wrapped(
        d, MARGIN, y, LEAD["headline"], serif_bold(33), INK,
        W - 2 * MARGIN, leading=39,
    )
    y += 4
    y = draw_wrapped(
        d, MARGIN, y, LEAD["body"], serif(19), (52, 48, 44),
        W - 2 * MARGIN, leading=25,
    )
    y += 10
    d.line([MARGIN, y, W - MARGIN, y], fill=CRIMSON, width=3)
    y += 12

    # === grid: 8 stories, 2 columns x 4 rows =============================
    col_w = (W - 2 * MARGIN - 28) // 2
    row_h = 145
    for i, s in enumerate(STORIES):
        col = i % 2
        row = i // 2
        x = MARGIN + col * (col_w + 28)
        top = y + row * row_h
        d.text((x, top), s["kicker"], font=sans_bold(13), fill=CRIMSON)
        ty = top + 19
        ty = draw_wrapped(
            d, x, ty, s["headline"], serif_bold(22), INK,
            col_w, leading=27,
        )
        ty += 3
        draw_wrapped(
            d, x, ty, s["body"], serif(17), (58, 54, 50),
            col_w, leading=21,
        )
        if col == 0:
            d.line(
                [x + col_w + 14, top + 2, x + col_w + 14, top + row_h - 6],
                fill=RULE, width=1,
            )
        if row < 3:
            d.line(
                [x, top + row_h, x + col_w, top + row_h],
                fill=RULE, width=1,
            )

    grid_bottom = y + 4 * row_h

    # === markets ticker ===================================================
    tick_y = grid_bottom + 6
    if tick_y + 40 > H:
        print(f"ERROR: layout overflows by {tick_y + 40 - H}px", file=sys.stderr)
        sys.exit(1)
    d.rectangle([0, tick_y, W, tick_y + 40], fill=CRIMSON_DARK)
    centered(d, W // 2, tick_y + 10, TICKER, sans_bold(16), (245, 238, 224))

    img.save(OUT, format="PNG", optimize=True, compress_level=9)
    size = os.path.getsize(OUT)
    print(f"wrote {OUT}: {W}x{H}, {size} bytes")
    if size > 1048576:
        print("ERROR: over the 1 MiB limit", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
