# Author: Alan (AIF31).
# Shared look for the study-guide figures (Manim Community 0.22.1), after 3Blue1Brown's
# style: black background, thin white strokes, grey boxes, blue and red-orange accents,
# Latin Modern (Computer Modern) text. STUDY_THEME=light gives a white-background copy
# for printed reports.
import os

from manim import (
    Arrow, CurvedArrow, Circle, DOWN, LEFT, RIGHT, UP, RoundedRectangle, Text, VGroup,
    config,
)

LIGHT = os.environ.get("STUDY_THEME", "dark") == "light"

if LIGHT:
    BG = "#FFFFFF"
    FG = "#1A1A1A"
    MUTED = "#6B6B6B"
    FAINT = "#C8C8C8"
    FILL = "#F1F1F1"
    BLUE = "#1C7EA6"     # clk_pix (video) side
    TEAL = "#138A80"
    RED = "#D9462E"      # clk_juego (game) side
    YELLOW = "#B58900"
    GREEN = "#1E9E5A"
    VIOLET = "#8A2BB0"
else:
    BG = "#000000"
    FG = "#FFFFFF"
    MUTED = "#9A9A9A"
    FAINT = "#3A3A3A"
    FILL = "#1C1C1C"
    BLUE = "#58C4DD"     # 3b1b blue: clk_pix (video) side
    TEAL = "#1FA89C"
    RED = "#FC6255"      # 3b1b red-orange: clk_juego (game) side
    YELLOW = "#FFEE33"
    GREEN = "#33FF99"
    VIOLET = "#C060E8"

# The game's own colours (RGB444 values from drawcon, written as 8-bit hex).
P1 = "#00DDFF"           # 0DF cyan
P2 = "#FF8800"           # F80 orange
GRID = "#AA22CC"         # A2C violet grid line

SERIF = "Latin Modern Roman"
MONO = "Latin Modern Mono"

config.background_color = BG


def text(s, size=28, color=None, mono=False, weight="NORMAL", slant="NORMAL"):
    """A label in the figure font."""
    return Text(s, font=MONO if mono else SERIF, font_size=size, color=color or FG,
                weight=weight, slant=slant)


def block(title, sub=None, width=3.0, height=1.3, color=None, fill=None, title_size=30,
          sub_size=20, mono_sub=False):
    """A rounded box with a title and an optional second line, like 3b1b's grey boxes."""
    box = RoundedRectangle(width=width, height=height, corner_radius=0.12,
                           stroke_color=color or FG, stroke_width=2.2,
                           fill_color=fill or FILL, fill_opacity=1.0)
    parts = [text(title, title_size, color or FG)]
    if sub:
        parts.append(text(sub, sub_size, MUTED, mono=mono_sub))
    label = VGroup(*parts).arrange(DOWN, buff=0.12)
    if label.width > width - 0.25:
        label.scale_to_fit_width(width - 0.25)
    label.move_to(box)
    return VGroup(box, label)


def state(name, color=None, radius=0.62, size=24, fill=None):
    """An FSM state: a circle with its name."""
    c = Circle(radius=radius, stroke_color=color or FG, stroke_width=2.4,
               fill_color=fill or FILL, fill_opacity=1.0)
    t = text(name, size, color or FG, mono=True)
    if t.width > 2 * radius - 0.18:
        t.scale_to_fit_width(2 * radius - 0.18)
    t.move_to(c)
    return VGroup(c, t)


def link(a, b, color=None, width=2.4, buff=0.08, tip=0.22):
    """A straight connector with an arrowhead, in the quiet grey of 3b1b's arrows."""
    return Arrow(a, b, buff=buff, stroke_width=width, color=color or MUTED,
                 max_tip_length_to_length_ratio=0.25, tip_length=tip)


def curved(a, b, angle=-0.9, color=None, width=2.4):
    return CurvedArrow(a, b, angle=angle, color=color or MUTED, stroke_width=width,
                       tip_length=0.2)


def caption(s, size=24, color=None):
    """A small caption line, placed by the caller."""
    return text(s, size, color or MUTED, slant="ITALIC")


__all__ = [
    "BG", "FG", "MUTED", "FAINT", "FILL", "BLUE", "TEAL", "RED", "YELLOW", "GREEN", "VIOLET",
    "P1", "P2", "GRID", "SERIF", "MONO", "LIGHT", "text", "block", "state", "link", "curved",
    "caption", "UP", "DOWN", "LEFT", "RIGHT",
]
