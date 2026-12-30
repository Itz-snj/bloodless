"""Writes the animated README images: python3 assets/generate.py"""
import pathlib
from html import escape

OUT = pathlib.Path(__file__).parent
BG, BONE, HOT, DIM = "#3d0810", "#f6e9da", "#ff6a4d", "#c08f86"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

FONT = {
    "b": ["X....", "X....", "XXXX.", "X...X", "X...X", "X...X", "XXXX."],
    "l": ["X.", "X.", "X.", "X.", "X.", "X.", "XX"],
    "o": [".....", ".....", ".XXX.", "X...X", "X...X", "X...X", ".XXX."],
    "d": ["....X", "....X", ".XXXX", "X...X", "X...X", "X...X", ".XXXX"],
    "e": [".....", ".....", ".XXX.", "X...X", "XXXXX", "X....", ".XXX."],
    "s": [".....", ".....", ".XXXX", "X....", ".XXX.", "....X", "XXXX."],
}


def frames(name, total, stops):
    """@keyframes from (seconds, css) stops."""
    return f"@keyframes {name}{{" + "".join(f"{t / total * 100:.2f}%{{{css}}}" for t, css in stops) + "}"


def svg(w, h, label, css, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">'
        f"<style>{css}</style>"
        f'<rect width="{w}" height="{h}" rx="14" fill="{BG}"/>{body}</svg>\n'
    )


def hero():
    """The wordmark is made of files: parked, partly renamed, killed, then restored."""
    T, P, X0, Y0 = 10, 22, 83, 74
    old = f"fill:{BONE};stroke:{BONE};fill-opacity:1"
    parked = f"fill:{BONE};stroke:{DIM};fill-opacity:0"
    new = f"fill:{HOT};stroke:{HOT};fill-opacity:1"
    css, body, col = [], [], 0
    for ch in "bloodless":
        rows = FONT[ch]
        for c in range(len(rows[0])):
            k = col + c
            park, land, back = 1.8 + k * 0.03, 3.5 + k * 0.06, 6.4 + k * 0.03
            stops = [(0, old), (park, old), (park + 0.12, parked)]
            if land < 4.7:  # the kill lands here
                stops += [(land, parked), (land + 0.12, new), (back, new)]
            else:
                stops += [(back, parked)]
            stops += [(back + 0.2, old), (T, old)]
            css.append(frames(f"c{k}", T, stops) + f".c{k}{{{old};animation:c{k} {T}s linear infinite}}")
            for r, row in enumerate(rows):
                if row[c] == "X":
                    x, y = X0 + k * P, Y0 + r * P
                    body.append(f'<path class="c{k}" stroke-width="1.5" d="M{x} {y}h12l6 6v12h-18z"/>')
        col += len(rows[0]) + 1
    lines = [
        (0.0, 1.7, BONE, "Rename thousands of files. Lose none of them."),
        (1.7, 4.75, BONE, "$ bloodless photos --find IMG --replace trip --apply"),
        (4.75, 6.2, HOT, "kill -9"),
        (6.2, 8.2, BONE, "$ bloodless undo photos"),
        (8.2, 10.0, BONE, "Restored the old names."),
    ]
    for i, (a, b, color, text) in enumerate(lines):
        on, off = "opacity:1", "opacity:0"
        stops = ([(0, on)] if a == 0 else [(0, off), (a - 0.01, off), (a, on)]) + [(b - 0.01, on)]
        stops += [] if b == T else [(b, off), (T, off)]
        if b == T:
            stops.append((T, on))
        css.append(frames(f"t{i}", T, stops) + f".t{i}{{opacity:{int(i == 0)};animation:t{i} {T}s linear infinite}}")
        body.append(f'<text class="t{i}" x="{X0}" y="306" font-family="{MONO}" font-size="26" fill="{color}">{escape(text)}</text>')
    css.append("@media(prefers-reduced-motion:reduce){*{animation:none!important}}")
    label = "bloodless, spelled out in files that are renamed, interrupted by kill -9, and restored"
    (OUT / "hero.svg").write_text(svg(1200, 366, label, "".join(css), "".join(body)))


def terminal():
    """A replay of a real run. The numbers and messages are copied from it."""
    T, CW, FS, LH, X0 = 15, 13.2, 22, 38, 48
    script = [  # (start, kind, text)
        (0.4, "cmd", "ls photos | grep -c IMG_"),
        (1.6, "out", "5000"),
        (2.2, "cmd", "bloodless photos --find IMG --replace trip --apply > /dev/null"),
        (4.0, "bad", "# killed partway through with kill -9"),
        (5.2, "cmd", "ls photos | grep -c trip_"),
        (6.4, "out", "558"),
        (7.0, "cmd", "bloodless photos --find IMG --replace trip --apply"),
        (8.4, "out", "An earlier rename was interrupted. Run: bloodless undo photos"),
        (9.2, "cmd", "bloodless undo photos"),
        (10.2, "out", "Restored the old names."),
        (10.8, "cmd", "ls photos | grep -c IMG_"),
        (11.9, "good", "5000"),
    ]
    color = {"cmd": BONE, "out": DIM, "bad": HOT, "good": BONE}
    css, body = [], []
    for i, (t, kind, text) in enumerate(script):
        y = 58 + i * LH
        shown = ("$ " + text) if kind == "cmd" else text
        w = len(shown) * CW
        weight = ' font-weight="700"' if kind in ("bad", "good") else ""
        line = f'<text x="{X0}" y="{y}" textLength="{w:.1f}" font-family="{MONO}" font-size="{FS}" fill="{color[kind]}"{weight}>{escape(shown)}</text>'
        if kind == "cmd":  # typed: a clip that widens one character at a time
            typed = min(1.0, len(text) * 0.03)
            css.append(
                f"@keyframes l{i}{{0%{{transform:scaleX(0)}}{t / T * 100:.2f}%{{transform:scaleX(0);animation-timing-function:steps({len(shown)})}}"
                f"{(t + typed) / T * 100:.2f}%,100%{{transform:scaleX(1)}}}}"
            )
            css.append(f".l{i}{{transform-origin:{X0}px 0;animation:l{i} {T}s linear infinite}}")
            body.append(f'<clipPath id="k{i}"><rect class="l{i}" x="{X0}" y="{y - 28}" width="{w:.1f}" height="38"/></clipPath><g clip-path="url(#k{i})">{line}</g>')
        else:
            css.append(frames(f"l{i}", T, [(0, "opacity:0"), (t - 0.01, "opacity:0"), (t, "opacity:1"), (T, "opacity:1")]))
            css.append(f".l{i}{{animation:l{i} {T}s linear infinite}}")
            body.append(f'<g class="l{i}">{line}</g>')
    css.append("@media(prefers-reduced-motion:reduce){*{animation:none!important}}")
    label = "Terminal: a 5,000-file rename is killed after 558 files, and bloodless undo restores all 5,000"
    (OUT / "demo.svg").write_text(svg(1000, 58 + len(script) * LH, label, "".join(css), "".join(body)))


def phases():
    """Two files swapping names: straight across would overwrite one, so both park first."""
    T, cols, rows = 8, (60, 440, 820), (96, 176)
    css, body = [], []
    for x, head in zip(cols, ("1. Journal the plan", "2. Park every file", "3. Land the new names")):
        body.append(f'<text x="{x}" y="50" font-family="{MONO}" font-size="21" fill="{BONE}">{head}</text>')
        for y in rows:
            body.append(f'<rect x="{x}" y="{y}" width="280" height="58" rx="6" fill="none" stroke="{DIM}" stroke-opacity=".45" stroke-dasharray="5 6"/>')
    # a.jpg -> b.jpg and b.jpg -> a.jpg, labels change as each file reaches a column
    for i, (names, fill, ys) in enumerate((
        (("a.jpg", ".bloodless-0.tmp", "b.jpg"), BONE, (rows[0], rows[0], rows[1])),
        (("b.jpg", ".bloodless-1.tmp", "a.jpg"), HOT, (rows[1], rows[1], rows[0])),
    )):
        d = i * 0.35
        at = [f"transform:translate({x}px,{y}px)" for x, y in zip(cols, ys)]
        ease = ";animation-timing-function:cubic-bezier(.2,.8,.2,1)"
        css.append(frames(f"m{i}", T, [(0, at[0]), (1.6 + d, at[0] + ease), (2.4 + d, at[1]), (4.0 + d, at[1] + ease), (4.8 + d, at[2]), (T, at[2])]))
        css.append(f".m{i}{{{at[2]};animation:m{i} {T}s linear infinite}}")
        label = ""
        spans = ((0, 2.0 + d), (2.0 + d, 4.4 + d), (4.4 + d, T))
        for j, (name, (a, b)) in enumerate(zip(names, spans)):
            stops = [(0, f"opacity:{int(j == 0)}")]
            if a:
                stops += [(a - 0.01, "opacity:0"), (a, "opacity:1")]
            stops += [(T, "opacity:1")] if b == T else [(b - 0.01, "opacity:1"), (b, "opacity:0"), (T, "opacity:0")]
            css.append(frames(f"n{i}{j}", T, stops) + f".n{i}{j}{{opacity:{int(j == 2)};animation:n{i}{j} {T}s linear infinite}}")
            label += f'<text class="n{i}{j}" x="22" y="37" font-family="{MONO}" font-size="21" font-weight="600" fill="{BG}">{name}</text>'
        body.append(f'<g class="m{i}"><rect width="280" height="58" rx="6" fill="{fill}"/>{label}</g>')
    css.append("@media(prefers-reduced-motion:reduce){*{animation:none!important}}")
    (OUT / "phases.svg").write_text(svg(1160, 270, "Two files swap names by moving to temporary names first", "".join(css), "".join(body)))


hero()
terminal()
phases()
