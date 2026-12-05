#!/usr/bin/env python3

"""Draw the news-image-20261204 entry: one 1024x1024 PNG summing up the
world news of Friday 4 December 2026.

Everything is drawn in code with Pillow (no external images, no photos,
no network, no AI-generated pixels). Pictograms are simple shapes;
words are set in system fonts, so nothing can come out garbled.

Facts (all from 4 December 2026 reporting):

- Lead: three oil tankers hit sea mines while leaving the Strait of
  Hormuz; the IRGC navy says three vessels struck mines on a route
  Tehran calls unauthorised. It is the third tanker blast in three
  days: two more tankers hit mines on Tuesday night. (Reuters, IRGC
  navy and UKMTO reports, Friday 4 December.)

- Israel: Netanyahu concedes on a unity government; the concession
  keeps coalition talks alive, officials say. (Reuters.)

- South Korea: Yoon's sentence cut to 23 years; the court reduces
  the term on appeal, officials say. (AP.)

- Bitcoin: Bitcoin falls to $52,358, a two-year low; lowest in two
  years as the sell-off deepens. (Reuters.)

- Lebanon: Hezbollah calls a "day of rage"; protests planned across
  Lebanon, officials say. (AP.)

- Also today: Romania ship collision; India fake alcohol kills 15;
  EU tariffs on China; Somalia cholera spreads; Syria clashes
  continue; US-Israel hackers strike.

Layout (1024 x 1024):

  navy masthead + date -> Hormuz lead panel (full width)
  -> 2x2 grid: Israel / South Korea / Bitcoin / Lebanon
  -> ALSO TODAY strip -> sources footer

"""

import math
import os

from PIL import Image, ImageDraw, ImageFont


# --- canvas and palette -----------------------------------------------------

CANVAS_W, CANVAS_H = 1024, 1024

PAPER = (247, 243, 234)
CARD = (255, 255, 255)
INK = (22, 22, 26)
INK_SOFT = (88, 84, 78)
NAVY = (20, 33, 61)
RED = (178, 34, 34)
GOLD = (233, 196, 106)
BLUE = (31, 78, 121)
PURPLE = (109, 64, 150)
BROWN = (124, 45, 18)
WHITE = (255, 255, 255)
MIST = (200, 205, 220)

SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def load_font(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, font, max_width):
    """Greedy word wrap; returns the lines that fit inside max_width."""
    lines, current = [], ""
    for word in text.split():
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


def draw_wrapped(draw, lines, x, y, font, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def draw_centred(draw, text, cx, y, font, fill):
    draw.text((cx - draw.textlength(text, font=font) / 2, y), text,
              font=font, fill=fill)


def star_points(cx, cy, outer_r, inner_r, spikes=8):
    """Vertices of a starburst, alternating outer and inner radius."""
    points = []
    for i in range(spikes * 2):
        angle = math.pi * i / spikes
        r = outer_r if i % 2 == 0 else inner_r
        points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
    return points


def tile_bg(draw, x, y, size, bg):
    draw.rounded_rectangle([x, y, x + size, y + size], radius=10, fill=bg)


# --- pictograms -------------------------------------------------------------

def paint_mine(draw, x, y, s, fg, bg):
    """Spiky sea mine on a rounded tile."""
    tile_bg(draw, x, y, s, bg)
    cx, cy = x + s * 0.5, y + s * 0.52
    for i in range(8):
        ang = math.pi * i / 4
        draw.line([
            (cx + s * 0.22 * math.cos(ang), cy + s * 0.22 * math.sin(ang)),
            (cx + s * 0.36 * math.cos(ang), cy + s * 0.36 * math.sin(ang)),
        ], fill=fg, width=5)
    draw.ellipse([cx - s * 0.22, cy - s * 0.22,
                  cx + s * 0.22, cy + s * 0.22], fill=fg)
    draw.ellipse([cx - s * 0.08, cy - s * 0.08,
                  cx + s * 0.08, cy + s * 0.08], fill=bg)


def paint_tanker(draw, x, y, s, fg, bg):
    """Tanker hull on waves, with a blast star above it."""
    tile_bg(draw, x, y, s, bg)
    cx, cy = x + s * 0.68, y + s * 0.26
    draw.polygon(star_points(cx, cy, s * 0.20, s * 0.09), fill=fg)
    draw.polygon([(x + s * 0.10, y + s * 0.52), (x + s * 0.88, y + s * 0.52),
                  (x + s * 0.78, y + s * 0.72), (x + s * 0.20, y + s * 0.72)],
                 fill=fg)
    draw.rectangle([x + s * 0.62, y + s * 0.34,
                    x + s * 0.78, y + s * 0.52], fill=fg)
    for wy in (0.78, 0.88):
        draw.arc([x + s * 0.08, y + s * wy,
                  x + s * 0.92, y + s * wy + 22],
                 180, 360, fill=fg, width=5)


def paint_parliament(draw, x, y, s, fg, bg):
    """Parliament building: pediment roof on four columns."""
    tile_bg(draw, x, y, s, bg)
    draw.polygon([(x + s * 0.10, y + s * 0.44), (x + s * 0.50, y + s * 0.16),
                  (x + s * 0.90, y + s * 0.44)], fill=fg)
    draw.rectangle([x + s * 0.14, y + s * 0.44,
                    x + s * 0.86, y + s * 0.50], fill=fg)
    for cx in (0.22, 0.41, 0.59, 0.78):
        draw.rectangle([x + s * (cx - 0.05), y + s * 0.52,
                        x + s * (cx + 0.05), y + s * 0.80], fill=fg)
    draw.rectangle([x + s * 0.14, y + s * 0.80,
                    x + s * 0.86, y + s * 0.86], fill=fg)


def paint_gavel(draw, x, y, s, fg, bg):
    """A judge's gavel: round head on a diagonal handle."""
    tile_bg(draw, x, y, s, bg)
    # Handle: a thick diagonal line from lower left to upper right.
    draw.line([(x + s * 0.20, y + s * 0.82), (x + s * 0.62, y + s * 0.40)],
              fill=fg, width=9)
    # Head: a rounded block at the top of the handle.
    draw.rounded_rectangle([x + s * 0.50, y + s * 0.14,
                            x + s * 0.86, y + s * 0.42],
                           radius=6, fill=fg)
    # Sound block under the head.
    draw.rectangle([x + s * 0.14, y + s * 0.74,
                    x + s * 0.42, y + s * 0.84], fill=fg)


def paint_coin(draw, x, y, s, fg, bg):
    """A coin: a filled circle with a bold B in the middle."""
    tile_bg(draw, x, y, s, bg)
    cx, cy = x + s * 0.5, y + s * 0.5
    draw.ellipse([cx - s * 0.34, cy - s * 0.34,
                  cx + s * 0.34, cy + s * 0.34], fill=fg)
    draw.ellipse([cx - s * 0.26, cy - s * 0.26,
                  cx + s * 0.26, cy + s * 0.26], outline=bg, width=3)
    font = load_font(SANS_BOLD, int(s * 0.44))
    text = "B"
    draw.text((cx - draw.textlength(text, font=font) / 2,
               cy - s * 0.24), text, font=font, fill=bg)


def paint_blast(draw, x, y, s, fg, bg):
    """Explosion star on a rounded tile."""
    tile_bg(draw, x, y, s, bg)
    cx, cy = x + s * 0.5, y + s * 0.52
    draw.polygon(star_points(cx, cy, s * 0.34, s * 0.15), fill=fg)
    draw.ellipse([cx - s * 0.07, cy - s * 0.07,
                  cx + s * 0.07, cy + s * 0.07], fill=bg)


# --- page sections ----------------------------------------------------------

def paint_masthead(draw):
    draw.rectangle([0, 0, CANVAS_W, 148], fill=NAVY)
    draw.rectangle([0, 148, CANVAS_W, 154], fill=RED)
    draw_centred(draw, "THE WORLD TODAY", CANVAS_W // 2, 22,
                 load_font(SERIF_BOLD, 58), WHITE)
    draw_centred(draw, "FRIDAY, 4 DECEMBER 2026", CANVAS_W // 2, 96,
                 load_font(SANS_BOLD, 28), GOLD)
    draw_centred(draw, "World news in one image", CANVAS_W // 2, 128,
                 load_font(SANS, 17), MIST)


def paint_lead(draw):
    px, py, pw, ph = 24, 168, 976, 300
    draw.rounded_rectangle([px, py, px + pw, py + ph], radius=12,
                           fill=CARD, outline=INK, width=2)

    paint_tanker(draw, px + 18, py + 16, 96, WHITE, RED)
    paint_mine(draw, px + 18, py + 128, 64, WHITE, NAVY)

    tx = px + 132

    draw.text((tx, py + 20), "STRAIT OF HORMUZ  \u2022  THREE TANKERS",
              font=load_font(SANS_BOLD, 18), fill=RED)

    draw.text((tx, py + 46), "Three tankers hit mines leaving Hormuz",
              font=load_font(SERIF_BOLD, 34), fill=INK)

    note = load_font(SANS, 18)

    draw.text((tx, py + 94),
              "IRGC navy says three vessels struck mines",
              font=note, fill=INK)

    draw.text((tx, py + 118),
              "on a route Tehran calls unauthorised.",
              font=note, fill=INK)

    draw.text((tx, py + 146), "Third tanker blast in three days",
              font=load_font(SANS_BOLD, 18), fill=INK)

    draw.text((tx, py + 170),
              "Two more tankers hit mines on Tuesday night.",
              font=note, fill=INK_SOFT)

    # source pill, pinned to the panel bottom
    lab_font = load_font(SANS_BOLD, 17)
    label = "Source: Reuters"
    lw = draw.textlength(label, font=lab_font) + 28
    ly = py + ph - 44
    draw.rounded_rectangle([tx, ly, tx + lw, ly + 32], radius=16, fill=NAVY)
    draw.text((tx + 14, ly + 6), label, font=lab_font, fill=WHITE)
    draw.text((tx + lw + 16, ly + 8),
              "IRGC navy and UKMTO reports, Friday 4 December",
              font=load_font(SANS, 15), fill=INK_SOFT)


def paint_grid(draw):
    gx, gy = 24, 484
    tw2, th2 = (CANVAS_W - 48 - 16) // 2, 176

    # Each tile: kicker, headline, fact line, icon painter, colour, source.
    # Every fact below is from the named wire's 4 Dec report, and claims
    # stay attributed in the text ("officials say", "court says").
    tiles = [
        ("ISRAEL  \u2022  UNITY GOVERNMENT",
         "Netanyahu concedes on unity government",
         "Concession keeps coalition talks alive, officials say",
         paint_parliament, PURPLE, "Reuters"),

        ("SOUTH KOREA  \u2022  YOON VERDICT",
         "Yoon's sentence cut to 23 years",
         "Court reduces the term on appeal, officials say",
         paint_gavel, BLUE, "AP"),

        ("BITCOIN  \u2022  MARKETS",
         "Bitcoin falls to $52,358, two-year low",
         "Lowest in two years as the sell-off deepens",
         paint_coin, GOLD, "Reuters"),

        ("LEBANON  \u2022  HEZBOLLAH",
         "Hezbollah calls a 'day of rage'",
         "Protests planned across Lebanon, officials say",
         paint_blast, BROWN, "AP"),
    ]

    kick_font = load_font(SANS_BOLD, 16)
    head_font = load_font(SANS_BOLD, 24)
    fact_font = load_font(SANS, 17)
    src_font = load_font(SANS, 13)

    for i, (kick, head, fact, painter, colour, src) in enumerate(tiles):
        x0 = gx + (i % 2) * (tw2 + 16)
        y0 = gy + (i // 2) * (th2 + 14)

        draw.rounded_rectangle([x0, y0, x0 + tw2, y0 + th2], radius=12,
                               fill=CARD, outline=INK, width=2)

        painter(draw, x0 + 14, y0 + 14, 84, WHITE, colour)

        tx = x0 + 112
        text_w = tw2 - 126

        draw.text((tx, y0 + 14), kick, font=kick_font, fill=colour)

        head_lines = wrap_text(draw, head, head_font, text_w)
        yy = draw_wrapped(draw, head_lines, tx, y0 + 38, head_font, INK, 30)

        fact_lines = wrap_text(draw, fact, fact_font, text_w)
        draw_wrapped(draw, fact_lines, tx, yy + 4, fact_font, INK_SOFT, 23)

        # per-item source, pinned to the card bottom
        draw.text((tx, y0 + th2 - 26), "Source: " + src,
                  font=src_font, fill=INK_SOFT)


def paint_also_today(draw):
    ay = 484 + 2 * 176 + 14 + 16

    draw.line([(24, ay), (CANVAS_W - 24, ay)], fill=INK, width=2)

    draw.text((24, ay + 10), "ALSO TODAY",
              font=load_font(SANS_BOLD, 19), fill=RED)

    item_font = load_font(SANS, 18)

    items = ("Romania: ship collision"
             "  \u2022  "
             "India: fake alcohol kills 15"
             "  \u2022  "
             "EU tariffs on China"
             "  \u2022  "
             "Somalia: cholera spreads"
             "  \u2022  "
             "Syria: clashes continue"
             "  \u2022  "
             "US-Israel hackers strike")

    lines = wrap_text(draw, items, item_font, CANVAS_W - 48)
    draw_wrapped(draw, lines, 24, ay + 40, item_font, INK, 24)


def paint_footer(draw):
    draw.line([(24, CANVAS_H - 44), (CANVAS_W - 24, CANVAS_H - 44)],
              fill=INK_SOFT, width=1)

    foot = ("Sources: Reuters, AP  \u2022  "
            "All events of 4 December 2026  \u2022  "
            "Drawn in code \u2014 no photographs")

    draw_centred(draw, foot, CANVAS_W // 2, CANVAS_H - 34,
                 load_font(SANS, 14), INK_SOFT)


def main():
    img = Image.new("RGB", (CANVAS_W, CANVAS_H), PAPER)
    draw = ImageDraw.Draw(img)

    paint_masthead(draw)
    paint_lead(draw)
    paint_grid(draw)
    paint_also_today(draw)
    paint_footer(draw)

    img.save("entry.png", optimize=True)

    print("saved entry.png", img.size)
    print("bytes:", os.path.getsize("entry.png"))


if __name__ == "__main__":
    main()
