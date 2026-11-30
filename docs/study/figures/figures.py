# Author: Alan (AIF31).
# Still figures for the study guide (Manim Community 0.22.1). Each scene is one PNG:
#   uv run --project ~/manimations --locked manim render -qh -s figures.py Overview
# STUDY_THEME=light renders the white-background copy for printed reports.
import numpy as np
from manim import (
    BLACK, DOWN, LEFT, ORIGIN, RIGHT, UL, UP, UR, DL, DR,
    Arrow, Brace, Circle, DashedLine, Dot, DoubleArrow, ImageMobject, Line, Rectangle,
    RoundedRectangle, Scene, Square, Triangle, VGroup, Polygon,
)
from manim.constants import RESAMPLING_ALGORITHMS

from frame_model import BIKE, render, sprite_address
from tron_style import (
    BG, BLUE, FAINT, FG, FILL, GREEN, LIGHT, MUTED, P1, P2, RED, TEAL, VIOLET, YELLOW,
    block, caption, link, text,
)

LINK = YELLOW            # the link blocks, where data crosses between the two clocks


def title(s):
    return text(s, 38).to_edge(UP, buff=0.32)


def tag(s, color=LINK, size=20):
    """A small label box that sits on an arrow, used for the link blocks."""
    t = text(s, size, color, mono=True)
    box = RoundedRectangle(width=t.width + 0.28, height=t.height + 0.22, corner_radius=0.08,
                           stroke_color=color, stroke_width=2.0, fill_color=BG, fill_opacity=1.0)
    t.move_to(box)
    return VGroup(box, t)


def elbow(points, color=None, width=2.4):
    """A connector through corner points, with an arrowhead on the last segment."""
    color = color or MUTED
    parts = [Line(points[i], points[i + 1], color=color, stroke_width=width)
             for i in range(len(points) - 2)]
    parts.append(Arrow(points[-2], points[-1], buff=0, color=color, stroke_width=width,
                       tip_length=0.2, max_tip_length_to_length_ratio=0.5))
    return VGroup(*parts)


def panel(title_s, lines, width, height, color, title_size=28, line_size=20, sub=None):
    """A box with a title and left-aligned lines."""
    box = RoundedRectangle(width=width, height=height, corner_radius=0.12, stroke_color=color,
                           stroke_width=2.4, fill_color=FILL, fill_opacity=1.0)
    head = [text(title_s, title_size, color)]
    if sub:
        head.append(text(sub, 18, MUTED))
    head = VGroup(*head).arrange(DOWN, buff=0.06)
    body = VGroup(*[text(l, line_size, FG) for l in lines]).arrange(DOWN, buff=0.12,
                                                                     aligned_edge=LEFT)
    content = VGroup(head, body).arrange(DOWN, buff=0.22)
    if content.width > width - 0.3:
        content.scale_to_fit_width(width - 0.3)
    content.move_to(box)
    return VGroup(box, content)


def legend(items, size=20):
    rows = []
    for color, label in items:
        chip = Square(0.22, stroke_width=0, fill_color=color, fill_opacity=1.0)
        rows.append(VGroup(chip, text(label, size, MUTED)).arrange(RIGHT, buff=0.14))
    return VGroup(*rows).arrange(RIGHT, buff=0.55)


# ---------------------------------------------------------------------------------------
# 1. The major blocks and the links between them
# ---------------------------------------------------------------------------------------
class Overview(Scene):
    def construct(self):
        self.add(title("The major blocks and how they connect"))
        self.add(legend([(RED, "clk_juego ≈ 60 Hz (game)"), (BLUE, "clk_pix 83.46 MHz (video)"),
                         (LINK, "link between the clocks")], size=19).shift(UP * 2.95))

        inputs = panel("Board inputs", ["BTNU R D L: P1 turns", "BTNC: Start", "SW0: Pause",
                                        "SW14–15: Points Goal", "CPU_RESET: reset"],
                       2.2, 2.9, FG, title_size=26, line_size=18).move_to([-5.9, 0.65, 0])
        page = panel("P2 web page", ["W A S D, Space"], 2.2, 1.2, FG, title_size=26,
                     line_size=18).move_to([-5.9, -2.25, 0])

        game_box = RoundedRectangle(width=2.8, height=5.2, corner_radius=0.14, stroke_color=RED,
                                    stroke_width=3.0, fill_color=FILL, fill_opacity=1.0)
        game_box.move_to([-2.2, -0.05, 0])
        game_head = VGroup(text("Game logic", 30, RED), text("one Step every 8 ticks", 17, MUTED)
                           ).arrange(DOWN, buff=0.06).next_to(game_box.get_top(), DOWN, buff=0.2)
        inner = VGroup(*[block(n, None, 2.45, 0.56, FG, title_size=21)
                         for n in ("Match control", "Round control", "Movement, Crashes",
                                   "Points and Lives", "Bike slide")]).arrange(DOWN, buff=0.17)
        inner.next_to(game_head, DOWN, buff=0.25)
        game = VGroup(game_box, game_head, inner)

        arena = block("Arena memory", "8192 Cells, 4 bits each", 2.8, 1.15, BLUE).move_to([3.4, 1.85, 0])
        video = block("Video output", "drawing, sprites, HUD, VGA", 2.8, 1.45, BLUE).move_to([3.4, -0.15, 0])
        board = block("Scoreboard driver", "scans 8 digits", 2.8, 1.15, BLUE).move_to([3.4, -2.25, 0])
        monitor = block("Monitor", "1280 × 800", 1.45, 1.05, FG, title_size=24).move_to([6.2, -0.15, 0])
        digits = block("7-segment", "P, L, GOAL", 1.45, 1.05, FG, title_size=24).move_to([6.2, -2.25, 0])
        self.add(inputs, page, game, arena, video, board, monitor, digits)

        gl, gr = game_box.get_left()[0], game_box.get_right()[0]
        a = link([inputs.get_right()[0], 0.65, 0], [gl, 0.65, 0])
        self.add(a, tag("2FF", size=18).move_to(a.get_center()))
        a = link([page.get_right()[0], -2.25, 0], [gl, -2.25, 0])
        self.add(a, tag("uart", size=17).move_to(a.get_center()))
        self.add(caption("receiver on clk_pix,", 16).next_to(page, DOWN, buff=0.1).align_to(page, LEFT),
                 caption("then uart_link", 16).next_to(page, DOWN, buff=0.38).align_to(page, LEFT))

        a = DoubleArrow([gr, 1.85, 0], [arena.get_left()[0], 1.85, 0], buff=0.05, color=MUTED,
                        stroke_width=2.4, tip_length=0.2)
        t = tag("arena_link").move_to(a.get_center())
        self.add(a, t, text("heads, Rewards taken", 16, MUTED).next_to(t, UP, buff=0.12),
                 text("neighbour codes", 16, MUTED).next_to(t, DOWN, buff=0.12))
        a = link([gr, -0.15, 0], [video.get_left()[0], -0.15, 0])
        t = tag("pos_link").move_to(a.get_center())
        self.add(a, t, text("Bike positions", 16, MUTED).next_to(t, UP, buff=0.12))
        a = link([gr, -2.25, 0], [board.get_left()[0], -2.25, 0])
        t = tag("seg7_link").move_to(a.get_center())
        self.add(a, t, text("Points, Lives", 16, MUTED).next_to(t, DOWN, buff=0.12))
        up = elbow([t.get_top(), [t.get_x(), -1.3, 0], [2.5, -1.3, 0], [2.5, video.get_bottom()[1], 0]])
        self.add(up, text("to the HUD", 16, MUTED).next_to(up[1], DOWN, buff=0.08))

        a = link(arena.get_bottom(), [3.4, video.get_top()[1], 0])
        self.add(a, text("Trails, Rewards", 16, MUTED).next_to(a, RIGHT, buff=0.1))
        a = link(video.get_right(), monitor.get_left())
        self.add(a, text("VGA", 16, MUTED).next_to(a, UP, buff=0.06))
        self.add(link(board.get_right(), digits.get_left()))
        self.add(caption("Inside a colour, blocks share one clock. A yellow tag is the only place "
                         "where data changes clock.", 20).to_edge(DOWN, buff=0.22))


# ---------------------------------------------------------------------------------------
# 2. One Arena request
# ---------------------------------------------------------------------------------------
class ArenaRequest(Scene):
    def construct(self):
        self.add(title("One Arena request, on the fast clock"))
        w, h = 2.4, 1.35
        prep = block("Prepare", "new Round", w, h, RED).move_to([-5.45, 1.55, 0])
        step = block("Step", "every 8 ticks", w, h, RED).move_to([-5.45, -0.65, 0])
        clear = block("Clear all Cells", "8192 writes, then heads", w, h, BLUE,
                      title_size=24).move_to([-2.75, 1.55, 0])
        write = block("Write 4 Cells", "2 Trails, 2 heads", w, h, BLUE,
                      title_size=24).move_to([-2.75, -0.65, 0])
        place = block("Place Rewards", "LFSR draws", w, h, BLUE, title_size=24).move_to([0.05, 0.45, 0])
        read = block("Read neighbours", "4 per head, 8 codes", w, h, BLUE,
                     title_size=24).move_to([2.8, 0.45, 0])
        answer = block("Answer", "codes to the game", w, h, RED, title_size=24).move_to([5.5, 0.45, 0])
        self.add(prep, step, clear, write, place, read, answer)
        self.add(link(prep.get_right(), clear.get_left()), link(step.get_right(), write.get_left()),
                 link(clear.get_right(), place.get_left() + UP * 0.3),
                 link(write.get_right(), place.get_left() + DOWN * 0.3),
                 link(place.get_right(), read.get_left()), link(read.get_right(), answer.get_left()))
        self.add(text("all 3 slots", 17, MUTED).next_to(place, UP, buff=0.12).shift(LEFT * 0.55),
                 text("or only the ones taken", 17, MUTED).next_to(place, DOWN, buff=0.12))

        # Timeline on the game clock.
        y0, x0, dx = -2.25, -5.6, 1.4
        axis = Line([x0 - 0.2, y0, 0], [x0 + 8 * dx + 0.3, y0, 0], color=MUTED, stroke_width=2)
        self.add(axis)
        marks = {0: ("Step", RED), 1: ("heads sent", FG), 4: ("codes back", BLUE), 8: ("next Step", RED)}
        for k in range(9):
            p = [x0 + k * dx, y0, 0]
            self.add(Line([p[0], y0 - 0.1, 0], [p[0], y0 + 0.1, 0], color=MUTED, stroke_width=2))
            self.add(text(f"k+{k}" if k else "k", 18, MUTED, mono=True).next_to(p, DOWN, buff=0.16))
            if k in marks:
                s, c = marks[k]
                self.add(Dot(p, radius=0.09, color=c), text(s, 19, c).next_to(p, UP, buff=0.18))
        self.add(text("game ticks", 18, MUTED).next_to(axis, LEFT, buff=0.1).shift(LEFT * 0.0)
                 .set_x(x0 - 0.9))
        self.add(VGroup(caption("A Step takes about 20 fast cycles (0.25 µs), a Prepare about 8,200 "
                                "(0.1 ms), the worst case 0.7 ms:", 19),
                        caption("all far below one 16.7 ms game tick.", 19)).arrange(DOWN, buff=0.08)
                 .to_edge(DOWN, buff=0.15))


# ---------------------------------------------------------------------------------------
# 3. The VGA frame: 1680 x 828 counts, 1280 x 800 visible
# ---------------------------------------------------------------------------------------
class VgaFrame(Scene):
    def construct(self):
        self.add(title("One VGA frame: 1680 × 828 clock cycles"))
        left, top, width, height = -6.0, 2.1, 8.2, 4.7
        sx, sy = width / 1680, height / 828

        def rect(h0, h1, v0, v1, color, opacity):
            r = Rectangle(width=(h1 - h0) * sx, height=max((v1 - v0) * sy, 0.001), stroke_width=0,
                          fill_color=color, fill_opacity=opacity)
            r.move_to([left + (h0 + h1) / 2 * sx, top - (v0 + v1) / 2 * sy, 0])
            return r

        def at(h, v):
            return [left + h * sx, top - v * sy, 0]

        self.add(rect(0, 1680, 0, 828, FAINT, 0.55))
        self.add(rect(336, 1616, 27, 827, VIOLET, 0.55))
        self.add(rect(0, 136, 0, 828, RED, 0.45))
        self.add(rect(0, 1680, 0, 3, RED, 1.0).stretch_to_fit_height(0.06))
        outline = Rectangle(width=width, height=height, stroke_color=FG, stroke_width=2)
        outline.move_to([left + width / 2, top - height / 2, 0])
        self.add(outline)
        self.add(text("visible: 1280 × 800", 30).move_to(at(976, 380)))
        self.add(VGroup(text("curr_x = hcnt − 336", 19, MUTED, mono=True),
                        text("curr_y = vcnt − 27", 19, MUTED, mono=True)).arrange(DOWN, buff=0.1)
                 .move_to(at(976, 500)))
        self.add(Dot(at(336, 27), radius=0.06, color=FG),
                 text("(0, 0)", 18, FG, mono=True).next_to(at(336, 27), DR, buff=0.08))
        self.add(Dot(at(1615, 826), radius=0.06, color=FG),
                 text("(1279, 799)", 18, FG, mono=True).next_to(at(1615, 826), UL, buff=0.08))
        self.add(text("hsync\nlow", 16, RED).move_to(at(68, 520)))
        self.add(text("back\nporch", 16, MUTED).move_to(at(236, 520)))
        fp = Arrow(at(1760, 700), at(1650, 700), buff=0, color=MUTED, stroke_width=2, tip_length=0.15)
        self.add(fp, text("front porch", 17, MUTED).next_to(fp, RIGHT, buff=0.08))

        for h, side in ((0, UP), (136, UP), (336, UP), (1616, UL), (1680, UR)):
            x = left + h * sx
            self.add(Line([x, top, 0], [x, top + 0.12, 0], color=MUTED, stroke_width=2),
                     text(str(h), 17, MUTED, mono=True).next_to([x, top + 0.12, 0], side, buff=0.05))
        self.add(text("hcnt", 18, MUTED, mono=True).next_to([left, top + 0.3, 0], LEFT, buff=0.2))
        for v, lab in ((27, "27"), (827, "827")):
            y = top - v * sy
            self.add(Line([left - 0.12, y, 0], [left, y, 0], color=MUTED, stroke_width=2),
                     text(lab, 17, MUTED, mono=True).next_to([left - 0.12, y, 0], LEFT, buff=0.06))
        self.add(text("vcnt", 18, MUTED, mono=True).next_to([left - 0.1, top - height / 2, 0], LEFT, buff=0.35))
        self.add(caption("vsync is high during lines 0–2: the thin red line at the top", 18)
                 .next_to(outline, DOWN, buff=0.25).align_to(outline, LEFT))

        facts = VGroup(
            text("one pixel per clock", 21),
            text("83.456 MHz: 11.98 ns per pixel", 18, MUTED),
            text("1680 cycles per line: 49.7 kHz", 18, MUTED),
            text("1680 × 828 = 1,391,040 cycles", 18, MUTED),
            text("per frame: 60.0 frames/s", 18, MUTED),
            text("colour forced to 0", 21),
            text("outside the visible area", 18, MUTED),
            text("hsync low, vsync high", 18, MUTED),
        ).arrange(DOWN, buff=0.13, aligned_edge=LEFT)
        facts[5].shift(DOWN * 0.15)
        facts[6].shift(DOWN * 0.15)
        facts[7].shift(DOWN * 0.15)
        facts.next_to(outline, RIGHT, buff=0.75).align_to(outline, UP).shift(DOWN * 0.3)
        self.add(facts)


# ---------------------------------------------------------------------------------------
# 4. Clock tree
# ---------------------------------------------------------------------------------------
class ClockTree(Scene):
    def construct(self):
        self.add(title("Two clocks from one 100 MHz crystal"))
        crystal = block("100 MHz", "board clock, pin E3", 2.3, 1.15, FG).move_to([-5.55, 1.6, 0])
        wizard = block("Clocking Wizard", "IP: one MMCM", 2.9, 1.15, FG).move_to([-2.0, 1.6, 0])
        pix = block("clk_pix", "83.456 MHz", 2.4, 1.15, BLUE).move_to([1.55, 1.6, 0])
        counter = block("Counter", "flips every 695,466", 2.9, 1.15, FG).move_to([1.55, -0.6, 0])
        bufg = block("BUFG", "global clock net", 2.3, 1.15, FG).move_to([-2.0, -0.6, 0])
        juego = block("clk_juego", "59.99997 Hz", 2.4, 1.15, RED).move_to([-5.55, -0.6, 0])
        self.add(crystal, wizard, pix, counter, bufg, juego)
        self.add(link(crystal.get_right(), wizard.get_left()), link(wizard.get_right(), pix.get_left()),
                 link(pix.get_bottom(), counter.get_top()), link(counter.get_left(), bufg.get_right()),
                 link(bufg.get_left(), juego.get_right()))
        self.add(text("100 × 28.375 ÷ 4 = 709.375 MHz inside, then ÷ 8.5", 18, MUTED)
                 .next_to(wizard, UP, buff=0.15))
        self.add(text("83,455,882 ÷ (2 × 695,466)", 18, MUTED).next_to(counter, DOWN, buff=0.12))
        users_pix = VGroup(text("VGA timing and drawing", 19), text("Arena memory, Rewards", 19),
                           text("HUD, Scoreboard scan", 19), text("UART receiver", 19)
                           ).arrange(DOWN, buff=0.1, aligned_edge=LEFT).next_to(pix, RIGHT, buff=0.55)
        users_game = VGroup(text("Match and Round control", 19), text("Movement and Crashes", 19),
                            text("Points and Lives", 19)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        users_game.next_to(juego, DOWN, buff=0.45).align_to(juego, LEFT)
        self.add(users_pix, users_game, link(pix.get_right(), users_pix.get_left(), color=BLUE),
                 link(juego.get_bottom(), [juego.get_x(), users_game.get_top()[1], 0], color=RED))

        rows = [("Step of a Bike", "8 ticks", "133 ms"), ("Crash pause", "120 ticks", "2 s"),
                ("Scoreboard view", "180 ticks", "3 s"), ("UART bit (115200 baud)", "724 clocks", "8.68 µs"),
                ("One 7-segment digit", "131,072 clocks", "1.57 ms")]
        table = VGroup()
        for i, (a, b, c) in enumerate(rows):
            y = -2.25 - i * 0.36
            table.add(VGroup(text(a, 19, FG).move_to([0, y, 0], aligned_edge=LEFT).set_x(-0.6, LEFT),
                             text(b, 19, MUTED, mono=True).set_y(y).set_x(2.75, LEFT),
                             text(c, 19, MUTED).set_y(y).set_x(5.05, LEFT)))
        for r in table:
            r[0].set_x(-0.6 + r[0].width / 2)
            r[1].set_x(2.75 + r[1].width / 2)
            r[2].set_x(5.05 + r[2].width / 2)
        self.add(text("Times counted from these clocks", 20, MUTED, slant="ITALIC")
                 .next_to(table, UP, buff=0.15).align_to(table, LEFT), table)


# ---------------------------------------------------------------------------------------
# 5. Drawing layers, with a modelled frame
# ---------------------------------------------------------------------------------------
LAYERS = [
    ("Border and Walls", "#FFFFFF"), ("HUD band", "#000000"), ("Bike 1", P1), ("Bike 2", P2),
    ("Rewards", "#FFEE33"), ("Trails", P1), ("Grid line and glow", "#AA22CC"),
    ("Sun", "#EE7766"), ("Sky bands", "#330055"),
]
# (feature x, y) in frame pixels, then where the number sits.
MARKS = [((13, 520), (80, 600)), ((640, 34), (640, 110)), ((488, 326), (400, 290)),
         ((808, 536), (900, 600)), ((168, 152), (250, 152)), ((360, 440), (330, 520)),
         ((992, 704), (1070, 660)), ((640, 300), (720, 230)), ((1130, 210), (1130, 210))]


class DrawLayers(Scene):
    def construct(self):
        self.add(title("Each pixel: the first layer that claims it wins"))
        img = ImageMobject(render())
        img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        img.width = 8.6
        img.move_to([2.55, -0.35, 0])
        self.add(img, Rectangle(width=img.width, height=img.height, stroke_color=MUTED,
                                stroke_width=1.5).move_to(img))
        x0, y0 = img.get_left()[0], img.get_top()[1]
        s = img.width / 1280

        rows = VGroup()
        for i, (name, color) in enumerate(LAYERS):
            num = VGroup(Circle(0.19, stroke_color=FG, stroke_width=2, fill_color=BG, fill_opacity=1),
                         text(str(i + 1), 18, FG))
            chip = Square(0.3, stroke_color=MUTED, stroke_width=1, fill_color=color, fill_opacity=1)
            rows.add(VGroup(num, chip, text(name, 22)).arrange(RIGHT, buff=0.18))
        rows.arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to([-4.85, -0.1, 0])
        self.add(rows)
        arrow = Arrow(rows.get_corner(UL) + LEFT * 0.35, rows.get_corner(DL) + LEFT * 0.35, buff=0,
                      color=MUTED, stroke_width=2.4, tip_length=0.2)
        self.add(arrow, text("priority", 18, MUTED).rotate(np.pi / 2).next_to(arrow, LEFT, buff=0.08))
        for i, ((fx, fy), (mx, my)) in enumerate(MARKS):
            f = [x0 + fx * s, y0 - fy * s, 0]
            m = [x0 + mx * s, y0 - my * s, 0]
            if (fx, fy) != (mx, my):
                self.add(Line(f, m, color="#FFFFFF", stroke_width=2), Dot(f, radius=0.04, color="#FFFFFF"))
            self.add(VGroup(Circle(0.17, stroke_color=BLACK if not LIGHT else FG, stroke_width=2,
                                   fill_color="#FFFFFF", fill_opacity=0.95),
                            text(str(i + 1), 17, "#000000")).move_to(m))
        self.add(VGroup(caption("A frame worked out from drawcon's rules: a model, not a photo.", 18),
                        caption("The sun is fixed; the grid pulses, the Trail stripes slide, a crashed "
                                "Bike blinks.", 18)).arrange(DOWN, buff=0.06).to_edge(DOWN, buff=0.12))


# ---------------------------------------------------------------------------------------
# 6. From a key press to the screen
# ---------------------------------------------------------------------------------------
class InputToScreen(Scene):
    def construct(self):
        self.add(title("From a press to the screen"))
        x0, dx = -5.3, 0.98
        axis_y = -2.0

        def tx(t):
            return x0 + t * dx

        axis = Line([tx(-0.3), axis_y, 0], [tx(11.4), axis_y, 0], color=MUTED, stroke_width=2)
        self.add(axis)
        for k in range(12):
            self.add(Line([tx(k), axis_y - 0.08, 0], [tx(k), axis_y + 0.08, 0], color=MUTED, stroke_width=2),
                     text(str(k), 18, MUTED, mono=True).next_to([tx(k), axis_y - 0.08, 0], DOWN, buff=0.1))
        self.add(caption("game ticks after the press (16.7 ms each)", 18).next_to(axis, DOWN, buff=0.5))
        for k in (0, 8):
            self.add(DashedLine([tx(k), axis_y, 0], [tx(k), 2.4, 0], color=FAINT, stroke_width=1.5,
                                dash_length=0.08))
        self.add(text("Steps happen every 8 ticks", 18, MUTED).move_to([tx(4), 2.55, 0]))

        def lane(y, name, color, events):
            self.add(text(name, 22, color).move_to([tx(-0.3), y + 0.8, 0], aligned_edge=LEFT))
            self.add(Line([tx(0.4), y, 0], [tx(events[-1][0]), y, 0], color=color, stroke_width=3))
            for i, (t, label, up) in enumerate(events):
                p = [tx(t), y, 0]
                self.add(Dot(p, radius=0.08, color=color))
                lab = text(label, 17, FG)
                lab.next_to(p, UP if up else DOWN, buff=0.14)
                self.add(lab)

        lane(1.25, "P1: board button", P1, [
            (0.4, "pressed", False), (2, "through 2FF", True), (3, "Pending Turn", False),
            (8, "Step: turn and move", True), (9, "next frame drawn", False)])
        lane(-0.55, "P2: key on the web page", P2, [
            (0.4, "key down, byte sent (87 µs)", False), (2, "uart_link", True),
            (3, "Pending Turn", False)])
        b = Brace(Line([tx(0.4), 0, 0], [tx(9), 0, 0]), DOWN, color=MUTED).shift(DOWN * 1.55)
        self.add(b)
        self.add(text("about 50 to 200 ms in all, mostly waiting for the next Step", 20, FG)
                 .next_to(b, DOWN, buff=0.08).shift(UP * 0.0).set_y(axis_y + 0.35)
                 .set_x(tx(4.7)))
        self.add(VGroup(caption("Inside a frame the pixel path is short: memories are read 2 pixels early,", 18),
                        caption("and the colour reaches the pins one clock (12 ns) after it is chosen.", 18))
                 .arrange(DOWN, buff=0.06).to_edge(DOWN, buff=0.12))


# ---------------------------------------------------------------------------------------
# 7. A link block: toggle, two flip-flops, copy
# ---------------------------------------------------------------------------------------
class LinkBlock(Scene):
    def construct(self):
        self.add(title("A link block: send a toggle, then copy the data"))
        self.add(DashedLine([-0.9, 2.6, 0], [-0.9, -2.3, 0], color=MUTED, dash_length=0.12, stroke_width=2))
        self.add(text("clk_juego side", 24, RED).move_to([-4.4, 2.55, 0]),
                 text("clk_pix side", 24, BLUE).move_to([3.0, 2.55, 0]))
        data = block("Data register", "held still", 2.6, 1.1, RED).move_to([-4.4, 1.2, 0])
        tgl = block("Toggle", "flips once per message", 2.6, 1.1, RED).move_to([-4.4, -1.0, 0])
        ff1 = block("FF 1", "may be metastable", 2.0, 1.1, BLUE, title_size=26, sub_size=18).move_to([0.35, -1.0, 0])
        ff2 = block("FF 2", "settled", 1.8, 1.1, BLUE, title_size=26, sub_size=18).move_to([2.6, -1.0, 0])
        cmp_ = block("Changed?", "not the last value", 2.1, 1.1, BLUE, title_size=24, sub_size=17).move_to([4.95, -1.0, 0])
        copy = block("Copy register", "loads on 'changed'", 2.6, 1.1, BLUE).move_to([3.0, 1.2, 0])
        use = block("Used here", None, 1.6, 0.8, FG, title_size=22).move_to([5.95, 1.2, 0])
        self.add(data, tgl, ff1, ff2, cmp_, copy, use)
        self.add(link(tgl.get_right(), ff1.get_left()), link(ff1.get_right(), ff2.get_left()),
                 link(ff2.get_right(), cmp_.get_left()), link(data.get_right(), copy.get_left()),
                 link(copy.get_right(), use.get_left()))
        self.add(elbow([cmp_.get_top(), [cmp_.get_x(), 0.2, 0], [3.0, 0.2, 0], copy.get_bottom()]))
        self.add(text("enable", 17, MUTED).move_to([4.3, 0.38, 0]))
        self.add(tag("sync_2ff", size=18).next_to(VGroup(ff1, ff2), DOWN, buff=0.15))
        self.add(text("data: at most 11.982 ns", 18, MUTED)
                 .next_to(Line(data.get_right(), copy.get_left()), UP, buff=0.12).set_x(-0.9))
        self.add(caption("The data is stable long before the toggle arrives, so copying it then is safe.",
                         20).move_to([0, -2.35, 0]))
        used = VGroup(
            text("pos_link: Bike positions → drawing, once per frame", 19, MUTED),
            text("seg7_link: Points, Lives → Scoreboard and HUD", 19, MUTED),
            text("arena_link: heads → Arena, neighbour codes ←", 19, MUTED),
            text("uart_link: P2 commands → game (with an answer toggle)", 19, MUTED),
        ).arrange(DOWN, buff=0.06, aligned_edge=LEFT).to_edge(DOWN, buff=0.15)
        self.add(used)


# ---------------------------------------------------------------------------------------
# 8. The LFSR that places the Rewards
# ---------------------------------------------------------------------------------------
class Lfsr(Scene):
    def construct(self):
        self.add(title("Where a Reward goes: a 32-bit LFSR"))
        state = 0x7A235027                   # the 3rd draw from the test seed 0x1D2C3B4A
        size, gap = 0.32, 0.02
        cells = VGroup()
        for i in range(32):
            bit = 31 - i
            tap = bit in (31, 21, 1, 0)
            sq = Square(size, stroke_color=RED if tap else MUTED, stroke_width=2.4 if tap else 1.4,
                        fill_color=FILL, fill_opacity=1)
            v = text(str((state >> bit) & 1), 19, RED if tap else FG, mono=True).move_to(sq)
            cells.add(VGroup(sq, v))
        cells.arrange(RIGHT, buff=gap).move_to([-0.3, 1.05, 0])
        self.add(cells)
        for bit in (31, 21, 12, 7, 6, 1, 0):
            c = cells[31 - bit]
            self.add(text(str(bit), 15, MUTED, mono=True).next_to(c, UP, buff=0.07))

        cy = Brace(VGroup(cells[19], cells[24]), UP, color=BLUE).shift(UP * 0.3)
        cx = Brace(VGroup(cells[25], cells[31]), UP, color=TEAL).shift(UP * 0.3)
        self.add(cy, text("cy = 32", 20, BLUE).next_to(cy, UP, buff=0.06),
                 cx, text("cx = 39", 20, TEAL).next_to(cx, UP, buff=0.06))
        sl = Arrow(cells[18].get_top() + UP * 0.95 + RIGHT * 0.0, cells[0].get_top() + UP * 0.95, buff=0,
                   color=MUTED, stroke_width=2, tip_length=0.18)
        self.add(sl, text("shift left", 18, MUTED).next_to(sl, UP, buff=0.06))

        xor = VGroup(Circle(0.27, stroke_color=RED, stroke_width=2.4, fill_color=BG, fill_opacity=1),
                     text("XOR", 15, RED)).move_to([2.0, -0.2, 0])
        self.add(xor)
        for bit in (31, 21):
            c = cells[31 - bit]
            self.add(elbow([c.get_bottom(), [c.get_x(), -0.2, 0], xor.get_left()], color=RED, width=2))
        for bit in (1, 0):
            c = cells[31 - bit]
            self.add(elbow([c.get_bottom(), [c.get_x(), 0.35, 0], [xor.get_x(), 0.35, 0], xor.get_top()],
                           color=RED, width=2))
        last = cells[31]
        loop_x = last.get_right()[0] + 0.35
        self.add(elbow([xor.get_bottom(), [xor.get_x(), -0.65, 0], [loop_x, -0.65, 0],
                        [loop_x, last.get_y(), 0], last.get_right()], color=RED, width=2))
        self.add(text("new bit 0", 17, RED).next_to([loop_x, -0.65, 0], DOWN, buff=0.08).shift(LEFT * 0.4))

        draws = [("1", "(123, 41)", "outside: try again"), ("2", "(85, 51)", "outside: try again"),
                 ("3", "(39, 32)", "empty: +1 Reward here"), ("4", "(10, 9)", "empty: +1 Reward here"),
                 ("5", "(114, 57)", "outside: try again"), ("6", "(1, 12)", "empty: +3 Reward here")]
        table = VGroup()
        for i, (a, b, c) in enumerate(draws):
            y = -1.45 - i * 0.37
            row = VGroup(text(f"draw {a}", 18, MUTED, mono=True), text(b, 18, FG, mono=True),
                         text(c, 18, GREEN if "empty" in c else MUTED))
            row[0].move_to([-6.5 + row[0].width / 2, y, 0])
            row[1].move_to([-4.9 + row[1].width / 2, y, 0])
            row[2].move_to([-3.1 + row[2].width / 2, y, 0])
            table.add(row)
        self.add(table)
        notes = VGroup(
            text("taps 31, 21, 1, 0: 2³² − 1 states before it repeats", 18),
            text("one draw = 32 shifts, done in one clock", 18, MUTED),
            text("candidate Cell = the low 13 bits", 18, MUTED),
            text("up to 64 draws, then scan for the first empty Cell", 18, MUTED),
            text("on the board it also steps every idle clock,", 18, MUTED),
            text("so the Rewards depend on when Start is pressed", 18, MUTED),
        ).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        notes.move_to([3.6, -2.2, 0])
        self.add(notes)
        self.add(caption("Draws from the fixed test seed 0x1D2C3B4A; the register shows draw 3.", 17)
                 .to_edge(DOWN, buff=0.1))


# ---------------------------------------------------------------------------------------
# 9. One sprite, four Headings
# ---------------------------------------------------------------------------------------
class SpriteRotation(Scene):
    def construct(self):
        self.add(title("One sprite ROM, four Headings"))
        names = ["Up", "Right", "Down", "Left"]
        addrs = ["{y, x}", "{~x, y}", "{~y, ~x}", "{x, ~y}"]
        px = 0.085
        panels = VGroup()
        for h in range(4):
            pix = VGroup()
            for ay in range(32):
                for ax in range(32):
                    c = int(BIKE[sprite_address(h, ax, ay)])
                    if c == 0:
                        continue
                    if c == 0x0F0:
                        c = 0x0DF
                    color = "#%02X%02X%02X" % (((c >> 8) & 15) * 17, ((c >> 4) & 15) * 17, (c & 15) * 17)
                    sq = Square(px, stroke_width=0, fill_color=color, fill_opacity=1)
                    sq.move_to([ax * px, -ay * px, 0])
                    pix.add(sq)
            frame = Square(32 * px, stroke_color=FAINT, stroke_width=1.5).move_to([15.5 * px, -15.5 * px, 0])
            cell = Square(16 * px, stroke_color=MUTED, stroke_width=1.5).move_to([15.5 * px, -15.5 * px, 0])
            cell.set_stroke(opacity=0.9)
            group = VGroup(frame, cell, pix)
            label = VGroup(text(names[h], 26, FG), text("address " + addrs[h], 20, BLUE, mono=True)
                           ).arrange(DOWN, buff=0.1)
            panels.add(VGroup(group, label.next_to(group, DOWN, buff=0.25)))
        panels.arrange(RIGHT, buff=0.55).move_to([0, 0.35, 0])
        self.add(panels)
        self.add(caption("The ROM holds the Bike pointing up (32 × 32 pixels, 12-bit colour). Swapping and "
                         "inverting the 5-bit row and column", 19).shift(DOWN * 2.55))
        self.add(caption("turns it with no extra memory: ~x is 31 − x. The inner square is the 16 × 16 "
                         "Cell; green pixels take the Player's colour.", 19).shift(DOWN * 2.95))
