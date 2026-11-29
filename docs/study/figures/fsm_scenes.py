# Author: Alan (AIF31).
# The two state machines, match_fsm and round_fsm, drawn and walked along a typical path.
# Render from this folder:
#   uv run --project "$HOME/manimations" --locked manim render -qh fsm_scenes.py MatchFSM
#   (STUDY_THEME=light for the white-background stills)
import numpy as np
from manim import (
    AnimationGroup, Create, Dot, FadeIn, FadeOut, GrowArrow, LaggedStart, MoveAlongPath,
    Scene, VGroup, linear, smooth,
)

from tron_style import (
    BLUE, DOWN, FG, FILL, LEFT, MUTED, RED, RIGHT, UP, caption, curved, link, state, text,
)

LABEL = 22        # transition label size
TAG = 20          # output tag size


def edge(a, b, color=None):
    """A straight arrow between the rims of two states."""
    ca, cb = a.get_center(), b.get_center()
    u = (cb - ca) / np.linalg.norm(cb - ca)
    return link(ca + u * a.r, cb - u * b.r, color=color, buff=0.04)


def reset_arrow(s, direction=UP):
    """The short reset arrow into the reset state."""
    end = s.get_center() + direction * s.r
    arr = link(end + direction * 0.75, end, buff=0.02)
    lab = text("reset", 18, MUTED).next_to(arr, direction, buff=0.08)
    return VGroup(arr, lab)


class FSMWalk(Scene):
    """Shared drawing and walking of a state diagram."""

    def draw(self, title, states, arrows, labels, extras):
        self.add(title)
        self.play(LaggedStart(*[FadeIn(s, scale=0.85) for s in states.values()],
                              lag_ratio=0.12, run_time=1.0))
        self.play(LaggedStart(*[GrowArrow(a) if not hasattr(a, "angle") else Create(a)
                                for a in arrows.values()], lag_ratio=0.08, run_time=0.9))
        self.play(FadeIn(VGroup(*labels, *extras)), run_time=0.4)

    def light(self, s, on=True):
        col = BLUE if on else s.base_color
        return AnimationGroup(s[0].animate.set_stroke(col, width=4.0 if on else 2.4),
                              s[1].animate.set_color(col))

    def walk(self, states, arrows, path, step=0.5):
        token = Dot(states[path[0]].get_center(), radius=0.09, color=BLUE)
        self.play(FadeIn(token, scale=0.5), self.light(states[path[0]]), run_time=0.3)
        for a, b in zip(path, path[1:]):
            arr = arrows[(a, b)]
            self.play(MoveAlongPath(token, arr, rate_func=smooth),
                      arr.animate.set_color(BLUE),
                      self.light(states[a], on=False),
                      run_time=step * 0.7)
            self.play(token.animate(rate_func=linear).move_to(states[b].get_center()),
                      self.light(states[b]), arr.animate.set_color(FG), run_time=step * 0.3)
        self.play(FadeOut(token), self.light(states[path[-1]], on=False),
                  *[a.animate.set_color(MUTED) for a in arrows.values()], run_time=0.4)
        self.wait(1.5)


def make_states(spec, r, size=24):
    """States of radius r; one font size for all, fitted to the longest name."""
    widest = max(text(name, size, mono=True).width for name, _, _ in spec.values())
    size = min(size, size * (2 * r - 0.24) / widest)
    out = {}
    for key, (name, pos, color) in spec.items():
        s = state(name, color=color, radius=r, size=size).move_to(pos)
        s.base_color = color or FG
        s.r = r
        out[key] = s
    return out


def lines(*rows, size=LABEL, color=None):
    """A short label on one or more centred lines."""
    return VGroup(*[text(t, size, color or FG) for t in rows]).arrange(DOWN, buff=0.05)


class MatchFSM(FSMWalk):
    def construct(self):
        title = VGroup(text("The Match", 38), text("match_fsm", 26, MUTED, mono=True)) \
            .arrange(RIGHT, buff=0.35, aligned_edge=DOWN).to_edge(UP, buff=0.35)

        top, bot = 0.75, -1.95
        st = make_states({
            "idle":  ("s_idle",  (-6.0, top, 0), None),
            "new":   ("s_new",   (-3.7, top, 0), None),
            "go":    ("s_go",    (-1.4, top, 0), None),
            "start": ("s_start", (0.9, top, 0), None),
            "play":  ("s_play",  (3.5, top, 0), None),
            "match": ("s_match", (6.1, top, 0), None),
            "crash": ("s_crash", (3.5, bot, 0), RED),
            "ready": ("s_ready", (0.9, bot, 0), None),
        }, r=0.56)
        ar = {}
        for a, b in [("idle", "new"), ("new", "go"), ("go", "start"), ("start", "play"),
                     ("play", "match"), ("play", "crash"), ("crash", "ready"),
                     ("ready", "start"), ("crash", "match")]:
            ar[(a, b)] = edge(st[a], st[b], color=RED if b == "crash" else None)
        ar[("match", "new")] = curved(st["match"].get_top() + 0.02 * UP,
                                      st["new"].get_top() + 0.02 * UP, angle=0.75)

        L = lambda s, c=None: text(s, LABEL, c or FG)
        labels = [
            L("Start").next_to(ar[("idle", "new")], UP, buff=0.1),
            L("1 tick").next_to(ar[("new", "go")], UP, buff=0.1),
            L("1 tick").next_to(ar[("go", "start")], UP, buff=0.1),
            lines("Arena", "ready").next_to(ar[("start", "play")], UP, buff=0.1),
            lines("Goal", "reached").next_to(ar[("play", "match")], UP, buff=0.1),
            L("Crash", RED).next_to(ar[("play", "crash")], LEFT, buff=0.12),
            L("Start").next_to(ar[("ready", "start")], RIGHT, buff=0.12),
            lines("2 s pause", "over").next_to(ar[("crash", "ready")], UP, buff=0.1),
            L("Match over").move_to(ar[("crash", "match")].get_center() + np.array([0.95, -0.35, 0])),
            L("Start").next_to(ar[("match", "new")].point_from_proportion(0.5), UP, buff=0.08),
        ]
        sub = text("0 Points, 3 Lives,", 18, MUTED)
        sub2 = text("Bikes to start", 18, MUTED)
        new_note = VGroup(sub, sub2).arrange(DOWN, buff=0.06).next_to(st["new"], DOWN, buff=0.15)
        ready_note = text("next Round", 18, MUTED).next_to(st["ready"], DOWN, buff=0.15)
        notes = VGroup(
            caption("SW0 (Pause) holds the state", 22),
            caption("Start = BTNC, or Space/Enter on P2's page", 22),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).to_corner(DOWN + LEFT, buff=0.45)
        extras = [reset_arrow(st["idle"]), new_note, ready_note, notes]

        self.draw(title, st, ar, labels, extras)
        self.walk(st, ar, ["idle", "new", "go", "start", "play", "crash", "ready", "start",
                           "play", "crash", "match", "new"], step=0.47)


class RoundFSM(FSMWalk):
    def construct(self):
        title = VGroup(text("One Round", 38), text("round_fsm", 26, MUTED, mono=True)) \
            .arrange(RIGHT, buff=0.35, aligned_edge=DOWN).to_edge(UP, buff=0.35)

        x, top, bot = 2.3, 0.95, -1.75
        st = make_states({
            "release": ("s_release", (-x, top, 0), None),
            "wait":    ("s_wait",    (x, top, 0), None),
            "run":     ("s_run",     (x, bot, 0), None),
            "crash":   ("s_crash",   (-x, bot, 0), RED),
        }, r=0.7)
        ar = {
            ("release", "wait"): edge(st["release"], st["wait"]),
            ("wait", "run"): edge(st["wait"], st["run"]),
            ("run", "crash"): edge(st["run"], st["crash"], color=RED),
            ("crash", "release"): edge(st["crash"], st["release"]),
        }
        L = lambda s, c=None: text(s, LABEL + 2, c or FG)
        labels = [
            L("Start released").next_to(ar[("release", "wait")], UP, buff=0.12),
            L("Start").next_to(ar[("wait", "run")], RIGHT, buff=0.15),
            L("Crash or Match over", RED).next_to(ar[("run", "crash")], DOWN, buff=0.12),
            VGroup(L("2 s pause over"), text("(Match not over)", 20, MUTED))
            .arrange(DOWN, buff=0.08).next_to(ar[("crash", "release")], LEFT, buff=0.15),
        ]

        def tag(s, where, *lines):
            g = VGroup(*[text(t, TAG, BLUE if "= 1" in t else MUTED, mono=True) for t in lines])
            return g.arrange(DOWN, aligned_edge=LEFT, buff=0.06).next_to(s, where, buff=0.2)

        tags = [
            tag(st["release"], LEFT, "load = 1"),
            tag(st["wait"], RIGHT, "load = 1"),
            tag(st["run"], RIGHT, "run = 1"),
            tag(st["crash"], LEFT, "load = 0", "run = 0"),
        ]
        legend = VGroup(
            caption("load: Bikes held at their start Cells", 22),
            caption("run: Bikes Step every 8 ticks", 22),
        ).arrange(RIGHT, buff=0.9).to_edge(DOWN, buff=0.4)
        extras = [reset_arrow(st["release"]), *tags, legend]

        self.draw(title, st, ar, labels, extras)
        self.walk(st, ar, ["release", "wait", "run", "crash", "release"], step=0.95)
