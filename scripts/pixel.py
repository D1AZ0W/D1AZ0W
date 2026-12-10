"""Tiny pixel-art toolkit: sprites, palettes and shared CSS for the README scenes."""
import math
import random

FONT = "'Courier New',Courier,monospace"

BASE_CSS = """
@keyframes tw{0%,100%{opacity:.2}50%{opacity:1}}
@keyframes bob{0%{transform:translateY(0)}50%{transform:translateY(-4px)}}
@keyframes fa{0%{opacity:1}50%{opacity:0}}
@keyframes fb{0%{opacity:0}50%{opacity:1}}
@keyframes drift{from{transform:translateX(-220px)}to{transform:translateX(1180px)}}
@keyframes pulse{0%,100%{opacity:.35}50%{opacity:.7}}
@keyframes rise{0%{transform:translateY(0);opacity:0}15%{opacity:1}100%{transform:translateY(-46px);opacity:0}}
@keyframes wave{0%,100%{transform:translateY(0)}50%{transform:translateY(3px)}}
@keyframes blink{0%,100%{opacity:1}50%{opacity:0}}
@keyframes eq{0%,100%{transform:scaleY(.15)}50%{transform:scaleY(1)}}
.tw{animation:tw 2.4s steps(4) infinite}
.bob{animation:bob .5s steps(1) infinite}
.slow{animation:bob 1.6s steps(1) infinite}
.fa{animation:fa .5s steps(1) infinite}
.fb{animation:fb .5s steps(1) infinite}
.pulse{animation:pulse 3s ease-in-out infinite}
.wave{animation:wave 1.2s steps(2) infinite}
.blink{animation:blink 1s steps(1) infinite}
.rise{animation:rise 3s linear infinite}
.eq{transform-box:fill-box;transform-origin:bottom;animation:eq 1s steps(6) infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def sprite(grid, pal, x, y, s, flip=False):
    out = []
    for j, row in enumerate(grid):
        if flip:
            row = row[::-1]
        i = 0
        while i < len(row):
            c = row[i]
            if c == '.' or c not in pal:
                i += 1
                continue
            k = i
            while k < len(row) and row[k] == c:
                k += 1
            out.append(f'<rect x="{x+i*s}" y="{y+j*s}" width="{(k-i)*s}" height="{s}" fill="{pal[c]}"/>')
            i = k
    return ''.join(out)


def svg(w, h, body, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'shape-rendering="crispEdges" font-family="{FONT}"><style>{BASE_CSS}{css}</style>{body}</svg>')


def stars(rng, n, x0, x1, y0, y1, colors=("#ffffff", "#ffe9a8", "#bfe6ff")):
    out = []
    for _ in range(n):
        x = rng.randrange(x0, x1) // 4 * 4
        y = rng.randrange(y0, y1) // 4 * 4
        s = rng.choice((4, 4, 4, 8))
        d = rng.random() * 3
        out.append(f'<rect class="tw" style="animation-delay:{d:.2f}s" x="{x}" y="{y}" width="{s}" height="{4 if s==4 else 4}" fill="{rng.choice(colors)}"/>')
    return ''.join(out)


def bands(w, y0, h, colors):
    n = len(colors)
    bh = math.ceil(h / n)
    return ''.join(f'<rect x="0" y="{y0+i*bh}" width="{w}" height="{bh}" fill="{c}"/>' for i, c in enumerate(colors))


def ridge(w, h, base, amp, color, seed, col=16, snow=None, step=8, freq=1.0):
    out = []
    for i in range(w // col + 1):
        v = (math.sin(i * 0.23 * freq + seed) * 0.55 + math.sin(i * 0.071 * freq + seed * 2.1) * 0.45
             + math.sin(i * 0.5 + seed * 3) * 0.12)
        hh = int(amp * (0.5 + 0.5 * v)) // step * step + step
        top = base - hh
        out.append(f'<rect x="{i*col}" y="{top}" width="{col}" height="{h-top}" fill="{color}"/>')
        if snow and hh > amp * snow[1]:
            sh = min(hh - int(amp * snow[1]) + step, step * 5)
            out.append(f'<rect x="{i*col}" y="{top}" width="{col}" height="{sh}" fill="{snow[0]}"/>')
    return ''.join(out)


# ---------------------------------------------------------------- sprites
HERO_PAL = {'h': '#2b2d57', 's': '#f1c9a0', 'd': '#1a1a2e', 'b': '#2ec4b6', 'B': '#1f9a8f',
            'k': '#ff9f43', 'K': '#d9731a', 'p': '#3d3f8f', 'f': '#16162e', 'y': '#ffe66d'}
HERO_BODY = [
    "..hhhh..",
    ".hhhhhh.",
    ".hssssh.",
    ".hsssds.",
    "..ssss..",
    "..bbbb..",
    "kkbbbbb.",
    "kKbbbbs.",
    "kKbBBb..",
    "..bbbb..",
    "..pppp..",
]
HERO_LEGS_A = ["..p..p..", "..p..p..", ".ff..ff."]
HERO_LEGS_B = ["...pp...", "...pp...", "...ff..."]

FOX_PAL = {'o': '#ff8a3d', 'w': '#fff1dc', 'd': '#1a1a2e', 'n': '#1a1a2e', 'O': '#d9631e'}
FOX = [
    "......o.o.",
    ".ooooooooo",
    "oooooooodn",
    "wooooooowww"[:10],
    ".O.OO.OO..",
    ".d.dd.dd..",
]

GHOST_PAL = {'g': '#b79cff', 'G': '#8a6cf0', 'w': '#ffffff', 'd': '#1a1a2e', 'm': '#ff6fb5'}
GHOST = [
    "..gggg..",
    ".gggggg.",
    "gggggggg",
    "gwdggwdg",
    "gggggggg",
    "gggmmggg",
    "GGGGGGGG",
    "gg.gg.gg",
    "g..gg..g",
]

BIRD_PAL = {'b': '#2b2d57'}
BIRD_UP = ["b.......b", ".b.....b.", "..bbbbb..", "....b...."]
BIRD_DN = ["....b....", "..bbbbb..", ".b.....b.", "b.......b"]

PINE_PAL = {'g': '#1f5c4a', 'G': '#2c7a5f', 't': '#5a3a22'}
PINE = [
    "...g...", "..ggg..", "..gGg..", ".ggggg.", ".gGGgg.", "ggggggg", "gGgggGg", "...t...", "...t...",
]

CLOUD_PAL = {'c': '#ffffff'}
CLOUD = ["...cccc....", ".cccccccc..", "ccccccccccc"]

FLAME_PAL = {'y': '#fff3a0', 'o': '#ffb02e', 'r': '#e5483a'}
FLAME_A = ["...y...", "..yoy..", "..yoo..", ".yooor.", ".ooorr.", ".orrrr.", "..rrr.."]
FLAME_B = ["....y..", "..yoy..", ".yoo...", ".yooor.", ".ooorr.", ".orrrr.", "..rrr.."]

NOTE_PAL = {'n': '#ff6fb5'}
NOTE = ["..nnn", "..n.n", "..n..", "..n..", "nnn..", "nnn.."]


def hero(x, y, s, bob=True, flip=False, walking=True):
    body = sprite(HERO_BODY, HERO_PAL, x, y, s, flip)
    ly = y + len(HERO_BODY) * s
    la = sprite(HERO_LEGS_A, HERO_PAL, x, ly, s, flip)
    lb = sprite(HERO_LEGS_B, HERO_PAL, x, ly, s, flip)
    if walking:
        legs = f'<g class="fa">{la}</g><g class="fb" opacity="0">{lb}</g>'
    else:
        legs = la
    return f'<g class="{"bob" if bob else ""}">{body}{legs}</g>'
