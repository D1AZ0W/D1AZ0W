"""Builds the static, animated pixel-art scenes into ../assets/. Run: python scripts/build_scenes.py"""
import math
import random
from pathlib import Path
from pixel import *

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)


def txt(x, y, s, size, fill, weight="bold", anchor="start", stroke=None, extra=""):
    s = s.replace("&", "&amp;")
    main = (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" {extra}>{s}</text>')
    if not stroke:
        return main
    off = max(2, size // 14)
    shadow = (f'<text x="{x+off}" y="{y+off}" font-size="{size}" font-weight="{weight}" fill="{stroke}" '
              f'text-anchor="{anchor}">{s}</text>')
    return shadow + main


def tree_row(xs, gy, s=4):
    return ''.join(sprite(PINE, PINE_PAL, x, gy - len(PINE) * s, s) for x in xs)


def ground(w, gy, h, grass="#4fb36a", grass2="#3d9a58", dirt="#7a4a2e", dirt2="#6a3f27", stone="#8a8fa8", seed=1):
    rng = random.Random(seed)
    o = [f'<rect x="0" y="{gy}" width="{w}" height="12" fill="{grass}"/>',
         f'<rect x="0" y="{gy+12}" width="{w}" height="{h-gy-12}" fill="{dirt}"/>']
    for i in range(0, w, 12):
        if rng.random() < .35:
            o.append(f'<rect x="{i}" y="{gy}" width="12" height="4" fill="{grass2}"/>')
    for _ in range(int(w / 14)):
        x = rng.randrange(0, w) // 4 * 4
        y = gy + 16 + rng.randrange(0, max(4, h - gy - 24)) // 4 * 4
        c = rng.choice((dirt2, dirt2, stone))
        o.append(f'<rect x="{x}" y="{y}" width="{rng.choice((8,12,16))}" height="8" fill="{c}"/>')
    return ''.join(o)


def clouds(specs, color_op=.85):
    out = []
    for (y, s, dur, delay, op) in specs:
        out.append(f'<g opacity="{op}" style="animation:drift {dur}s linear {delay}s infinite">'
                   f'{sprite(CLOUD, CLOUD_PAL, 0, y, s)}</g>')
    return ''.join(out)


def flags(x0, x1, y0, sag):
    cols = ["#2e7bd6", "#f4f4f4", "#d83b3b", "#3fae5a", "#f2c53d"]
    n = 11
    pts = []
    out = [f'<rect x="{x0-6}" y="{y0-10}" width="6" height="90" fill="#6b4a2e"/>',
           f'<rect x="{x1}" y="{y0-10}" width="6" height="90" fill="#6b4a2e"/>']
    for i in range(n):
        t = (i + .5) / n
        x = x0 + (x1 - x0) * t
        y = y0 + sag * math.sin(math.pi * t)
        pts.append((x, y))
    out.append('<path d="M%d %d %s" fill="none" stroke="#e9dcff" stroke-width="2"/>' % (
        x0, y0, ' '.join('L%d %d' % (x, y) for x, y in pts) + ' L%d %d' % (x1, y0)))
    for i, (x, y) in enumerate(pts):
        out.append(f'<g class="wave" style="animation-delay:{i*0.11:.2f}s"><rect x="{int(x)-8}" y="{int(y)}" width="16" height="14" fill="{cols[i%5]}"/>'
                   f'<rect x="{int(x)-8}" y="{int(y)+10}" width="16" height="4" fill="#00000022"/></g>')
    return ''.join(out)


def circle_blocks(cx, cy, r, b, color):
    o = []
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            if i * i + j * j <= r * r + 1:
                o.append(f'<rect x="{cx+i*b}" y="{cy+j*b}" width="{b}" height="{b}" fill="{color}"/>')
    return ''.join(o)


# ---------------------------------------------------------------- HERO
def hero_scene():
    W, H, GY = 960, 340, 272
    rng = random.Random(7)
    sky = bands(W, 0, 250, ['#1d1240', '#2a1856', '#3b1f68', '#52277a', '#6c3085', '#8a3a8c', '#a94a8e',
                           '#c85d8a', '#e47585', '#f6917d', '#ffb07a', '#ffcf8b'])
    b = [sky, stars(rng, 34, 0, 940, 0, 90)]
    b.append(f'<g class="pulse">{circle_blocks(700, 190, 9, 10, "#ffd27a")}</g>')
    b.append(circle_blocks(700, 190, 6, 10, "#ffe9a8"))
    b.append(clouds([(70, 6, 60, 0, .35), (120, 4, 80, -30, .3), (40, 5, 95, -55, .3)]))
    b.append(ridge(W, H, 250, 130, '#8e5fa8', 1.3, snow=('#f3e9ff', .66)))
    b.append(ridge(W, H, 270, 90, '#5a3d8f', 4.2, snow=('#d8c8f5', .8)))
    b.append(ridge(W, H, 285, 50, '#3a2a6b', 8.4))
    b.append(tree_row([20, 64, 380, 470, 600, 640, 820, 880], GY))
    b.append(ground(W, GY, H))
    b.append(flags(560, 930, 28, 30))
    # trailing ghost sneaking out from behind the boulder
    b.append('<g style="animation:peek 6s steps(1) infinite">' + sprite(GHOST, GHOST_PAL, 150, GY - 36, 4) + '</g>')
    b.append(f'<rect x="146" y="{GY-32}" width="44" height="32" fill="#7d7f9c"/><rect x="154" y="{GY-40}" width="28" height="8" fill="#7d7f9c"/>'
             f'<rect x="146" y="{GY-8}" width="44" height="8" fill="#63657f"/><rect x="162" y="{GY-24}" width="8" height="8" fill="#9a9cb8"/>')
    b.append(f'<g class="bob" style="animation-duration:.5s">{sprite(FOX, FOX_PAL, 236, GY - 24, 4)}</g>')
    b.append(hero(300, GY - 14 * 4, 4))
    # birds
    for y, dur, dl in ((70, 22, 0), (110, 30, -12)):
        b.append(f'<g style="animation:drift {dur}s linear {dl}s infinite"><g class="fa" style="animation-duration:.8s">{sprite(BIRD_UP, BIRD_PAL, 0, y, 3)}</g>'
                 f'<g class="fb" opacity="0" style="animation-duration:.8s">{sprite(BIRD_DN, BIRD_PAL, 0, y, 3)}</g></g>')
    b.append(txt(40, 62, "HI, I'M", 22, '#ffd27a', stroke='#1d1240'))
    b.append(txt(36, 128, "ANSH", 72, '#ffffff', stroke='#1d1240'))
    b.append(txt(40, 164, "FULLSTACK DEV  +  COMPUTER VISION", 17, '#ffffff', stroke='#1d1240'))
    b.append(txt(40, 188, "KATHMANDU  ·  NEPAL", 14, '#ffd27a', stroke='#1d1240'))
    css = "@keyframes peek{0%,34%{transform:translateX(0)}35%,60%{transform:translateX(-30px)}61%,100%{transform:translateX(0)}}"
    return svg(W, H, ''.join(b), css)


# ---------------------------------------------------------------- NIGHT CODING
def code_lines(rng, n):
    cols = ['#b48cff', '#5ee7ff', '#ff6fb5', '#ffd866', '#7ee787', '#8b86a8']
    out, y = [], 0
    for i in range(n):
        x = 30 + rng.choice((0, 0, 12, 24, 24, 36))
        segs = []
        for _ in range(rng.randint(2, 4)):
            w = rng.choice((18, 24, 30, 42, 54, 66))
            segs.append(f'<rect x="{x}" y="{y}" width="{w}" height="6" fill="{rng.choice(cols)}"/>')
            x += w + 8
        out.append(f'<rect x="10" y="{y}" width="10" height="6" fill="#3a3560"/>' + ''.join(segs))
        y += 14
    return ''.join(out), y


def night_scene():
    W, H = 960, 300
    rng = random.Random(11)
    b = [f'<rect width="{W}" height="{H}" fill="#17122b"/>']
    # window
    b.append('<rect x="40" y="36" width="230" height="170" fill="#3a2f66"/>')
    b.append(bands(214, 44, 154, ['#0b1030', '#101a45', '#16275a', '#1d3470']).replace('x="0"', 'x="48"'))
    b.append(stars(rng, 12, 52, 256, 48, 130))
    b.append(circle_blocks(214, 84, 3, 8, '#fff4c2'))
    b.append(f'<g transform="translate(48,0)">{ridge(214, 198, 198, 60, "#0a0f28", 3.3, snow=("#cfe0ff", .75))}</g>')
    b.append('<rect x="40" y="36" width="230" height="6" fill="#4b3f80"/><rect x="40" y="200" width="230" height="6" fill="#4b3f80"/>'
             '<rect x="152" y="36" width="6" height="170" fill="#4b3f80"/><rect x="40" y="116" width="230" height="6" fill="#4b3f80"/>')
    b.append('<rect x="30" y="206" width="250" height="10" fill="#4b3f80"/>')
    # ghost peeking behind the monitor
    b.append('<g style="animation:peek2 5s steps(1) infinite">' + sprite(GHOST, GHOST_PAL, 664, 66, 4) + '</g>')
    # monitor
    b.append('<rect x="420" y="44" width="282" height="160" fill="#0c0a18"/><rect x="420" y="44" width="282" height="6" fill="#2a2347"/>')
    b.append('<rect x="432" y="56" width="258" height="130" fill="#0e0b1f"/>')
    cl, total = code_lines(rng, 22)
    b.append('<clipPath id="scr"><rect x="432" y="56" width="258" height="130"/></clipPath>')
    b.append(f'<g clip-path="url(#scr)"><g transform="translate(432,62)"><g style="animation:scroll 18s steps(44) infinite">{cl}<g transform="translate(0,{total})">{cl}</g></g></g></g>')
    b.append('<rect class="blink" x="650" y="172" width="8" height="10" fill="#ffffff"/>')
    b.append('<rect x="548" y="204" width="30" height="14" fill="#2a2347"/><rect x="520" y="216" width="86" height="8" fill="#2a2347"/>')
    # desk
    b.append('<rect x="0" y="224" width="960" height="16" fill="#6b4a2e"/><rect x="0" y="240" width="960" height="60" fill="#4a3320"/>')
    b.append('<rect x="0" y="224" width="960" height="4" fill="#8a6038"/>')
    # keyboard
    b.append('<rect x="448" y="212" width="190" height="12" fill="#2a2347"/>')
    for i in range(18):
        c = '#5ee7ff' if i % 5 == 0 else '#443d73'
        b.append(f'<rect class="tw" style="animation-delay:{(i*0.37)%2:.2f}s" x="{452+i*10}" y="214" width="8" height="3" fill="{c}"/>')
    # lamp
    b.append('<polygon points="330,92 420,224 286,224" fill="#ffd27a" class="pulse" opacity=".14"/>')
    b.append('<rect x="318" y="208" width="30" height="16" fill="#3a3560"/><rect x="330" y="120" width="6" height="88" fill="#3a3560"/>'
             '<rect x="322" y="104" width="36" height="16" fill="#ffd27a"/><rect x="322" y="116" width="36" height="4" fill="#d9a23a"/>')
    # mug + steam
    b.append('<rect x="740" y="192" width="30" height="32" fill="#e8e1ff"/><rect x="770" y="198" width="8" height="18" fill="#e8e1ff"/>'
             '<rect x="744" y="196" width="22" height="6" fill="#5b3a29"/><rect x="740" y="216" width="30" height="8" fill="#c9bfee"/>')
    for i, dx in enumerate((746, 754, 762)):
        b.append(f'<g class="rise" style="animation-delay:{i*0.9:.1f}s"><rect x="{dx}" y="180" width="4" height="8" fill="#e8e1ff" opacity=".7"/><rect x="{dx+4}" y="170" width="4" height="8" fill="#e8e1ff" opacity=".5"/></g>')
    # sleeping fox + zzz
    b.append(f'<g class="slow">{sprite(FOX, FOX_PAL, 820, 264, 4)}</g>')
    b.append(f'<rect x="808" y="284" width="60" height="8" fill="#d9731a" opacity=".0"/>')
    for i, (dx, dy) in enumerate(((870, 252), (884, 236), (898, 220))):
        b.append(f'<g class="rise" style="animation-delay:{i*0.8:.1f}s">{txt(dx, dy, "z", 14 + i*4, "#cfc4ff", extra="")}</g>')
    # label
    b.append(txt(40, 258, "LATE-NIGHT BUILD SESSION", 16, '#ffd27a'))
    b.append(txt(40, 280, "dark mode: on  ·  coffee: on  ·  bugs: pending", 13, '#b9b0e0', weight="normal"))
    css = ("@keyframes scroll{from{transform:translateY(0)}to{transform:translateY(-TOTALpx)}}"
           "@keyframes peek2{0%,40%{transform:translateX(0)}41%,70%{transform:translateX(34px)}71%,100%{transform:translateX(0)}}").replace("TOTAL", str(total))
    return svg(W, H, ''.join(b), css)


# ---------------------------------------------------------------- NOW PLAYING
def music_scene():
    W, H = 960, 190
    rng = random.Random(5)
    b = [f'<rect width="{W}" height="{H}" fill="#1a1236"/>',
         '<rect x="0" y="0" width="960" height="6" fill="#ff6fb5"/><rect x="0" y="184" width="960" height="6" fill="#5ee7ff"/>',
         stars(rng, 14, 0, 940, 10, 170, colors=("#ffffff", "#b79cff"))]
    # fox with headphones
    b.append('<rect x="40" y="130" width="150" height="40" fill="#2a1f55"/>')
    b.append(f'<g class="bob" style="animation-duration:.6s">{sprite(FOX, FOX_PAL, 70, 82, 7)}'
             '<rect x="104" y="64" width="46" height="8" fill="#ff6fb5"/><rect x="98" y="72" width="8" height="26" fill="#ff6fb5"/>'
             '<rect x="146" y="72" width="8" height="26" fill="#ff6fb5"/>'
             '<rect class="pulse" x="92" y="86" width="14" height="30" fill="#5ee7ff" opacity=".6"/>'
             '<rect class="pulse" x="148" y="86" width="14" height="30" fill="#5ee7ff" opacity=".6"/></g>')
    for i, (x, y) in enumerate(((200, 100), (222, 80), (176, 60))):
        b.append(f'<g class="rise" style="animation-delay:{i*0.9:.1f}s">{sprite(NOTE, NOTE_PAL, x, y, 4)}</g>')
    b.append(txt(300, 54, "NOW PLAYING", 14, '#5ee7ff'))
    b.append(txt(300, 90, "synthwave to ship code to", 24, '#ffffff'))
    b.append(txt(300, 114, "queue: chiptune · lo-fi · lobby music", 13, '#b9b0e0', weight="normal"))
    b.append('<rect x="300" y="132" width="360" height="10" fill="#2a1f55"/>')
    b.append('<rect x="300" y="132" width="360" height="10" fill="#ff6fb5" style="transform-box:fill-box;transform-origin:left;animation:prog 24s linear infinite"/>')
    cols = ['#ff6fb5', '#ff6fb5', '#b79cff', '#b79cff', '#5ee7ff', '#5ee7ff']
    for i in range(22):
        x = 690 + i * 11
        h = rng.randrange(40, 100)
        d = .6 + rng.random() * .9
        b.append(f'<rect class="eq" style="animation-duration:{d:.2f}s;animation-delay:{-rng.random():.2f}s" x="{x}" y="{150-h}" width="8" height="{h}" fill="{cols[i*6//22]}"/>')
    css = "@keyframes prog{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
    return svg(W, H, ''.join(b), css)


# ---------------------------------------------------------------- STARGAZING
def stars_scene():
    W, H = 960, 300
    rng = random.Random(21)
    b = [bands(W, 0, 280, ['#060b24', '#0a1236', '#0f1c4a', '#142a5c', '#1a3a6b', '#1f4a78', '#265a80']),
         stars(rng, 70, 0, 940, 0, 190)]
    # aurora
    for k, (col, base, dly) in enumerate((('#3dffb0', 70, 0), ('#5ee7ff', 100, -3), ('#b79cff', 130, -6))):
        cols = []
        for i in range(0, 80):
            y = base + int(26 * math.sin(i * .21 + k * 1.3) + 14 * math.sin(i * .09 + k))
            hh = 70 + int(24 * math.sin(i * .17 + k * 2))
            cols.append(f'<rect x="{i*12}" y="{y//4*4}" width="12" height="{hh}" fill="url(#au{k})"/>')
        b.append(f'<defs><linearGradient id="au{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col}" stop-opacity=".0"/>'
                 f'<stop offset=".25" stop-color="{col}" stop-opacity=".6"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient></defs>')
        b.append(f'<g style="animation:aur 9s ease-in-out {dly}s infinite">{"".join(cols)}</g>')
    # shooting star
    trail = ''.join(f'<rect x="{i*8}" y="{-i*4}" width="8" height="4" fill="#ffffff" opacity="{1-i*0.09:.2f}"/>' for i in range(10))
    b.append(f'<g style="animation:shoot 8s linear infinite"><g transform="translate(0,0)">{trail}</g></g>')
    b.append(ridge(W, H, 250, 170, '#16316a', 2.1, snow=('#dfe9ff', .62)))
    b.append(ridge(W, H, 270, 90, '#0e2150', 6.6, snow=('#9fb6e6', .85)))
    b.append(tree_row([30, 70, 120, 840, 890, 930], 272))
    b.append('<rect x="0" y="262" width="960" height="40" fill="#08122e"/><rect x="560" y="254" width="220" height="16" fill="#0b1a40"/>')
    # boulder + ghost
    b.append('<g style="animation:peek3 7s steps(1) infinite">' + sprite(GHOST, GHOST_PAL, 700, 218, 4) + '</g>')
    b.append('<rect x="696" y="226" width="48" height="30" fill="#2b3a66"/><rect x="704" y="218" width="30" height="8" fill="#2b3a66"/>')
    b.append(hero(610, 254 - 14 * 4, 4, bob=False, walking=False))
    b.append(sprite(FOX, FOX_PAL, 660, 254 - 24, 4))
    b.append(txt(40, 44, "KATHMANDU  ·  NIGHT SHIFT", 15, '#9fe8ff'))
    b.append(txt(40, 68, "make a wish. ship the fix.", 13, '#b9c8f0', weight="normal"))
    css = ("@keyframes aur{0%,100%{opacity:.35;transform:translateX(-14px)}50%{opacity:.85;transform:translateX(14px)}}"
           "@keyframes shoot{0%,60%{transform:translate(820px,20px);opacity:0}62%{opacity:1}78%{transform:translate(460px,200px);opacity:0}100%{opacity:0}}"
           "@keyframes peek3{0%,45%{transform:translateX(0)}46%,70%{transform:translateX(-26px)}71%,100%{transform:translateX(0)}}")
    return svg(W, H, ''.join(b), css)


# ---------------------------------------------------------------- CAMPFIRE
def camp_scene():
    W, H, GY = 960, 330, 262
    rng = random.Random(33)
    b = [bands(W, 0, 262, ['#070a1f', '#0b1030', '#111a45', '#16235a', '#1c2d6a']),
         stars(rng, 55, 0, 940, 0, 150),
         circle_blocks(850, 64, 3, 8, '#fff4c2'),
         ridge(W, H, 262, 110, '#101b4a', 5.5, snow=('#cdd9ff', .72)),
         tree_row([10, 50, 96, 140, 760, 800, 850, 900, 940], GY, 5),
         ground(W, GY, H, grass='#2e7d5b', grass2='#26694c', dirt='#4a3320', dirt2='#3d2a1a', seed=9)]
    # tent
    tx, tw = 560, 190
    rows = ''.join(f'<rect x="{tx+tw//2-(i+1)*8}" y="{GY-96+i*8}" width="{(i+1)*16}" height="8" fill="{"#e0613a" if i%2==0 else "#c9502e"}"/>' for i in range(12))
    # ghost behind the tent, peeking out the right side
    b.append('<g style="animation:peek4 8s steps(1) infinite">' + sprite(GHOST, GHOST_PAL, tx + tw // 2 + 12, GY - 36, 4) + '</g>')
    b.append(rows)
    b.append(f'<rect x="{tx+tw//2-16}" y="{GY-48}" width="32" height="48" fill="#2b1608"/>')
    # fire glow
    b.append('<defs><radialGradient id="glow"><stop offset="0" stop-color="#ffb347" stop-opacity=".55"/><stop offset="1" stop-color="#ff9a3c" stop-opacity="0"/></radialGradient></defs>'
             '<circle class="pulse" cx="360" cy="236" r="150" fill="url(#glow)"/>')
    b.append('<rect x="332" y="248" width="60" height="10" fill="#5a3a22"/><rect x="340" y="240" width="44" height="8" fill="#6b4a2e"/>')
    b.append(f'<g class="fa" style="animation-duration:.6s">{sprite(FLAME_A, FLAME_PAL, 338, 188, 8)}</g>'
             f'<g class="fb" opacity="0" style="animation-duration:.6s">{sprite(FLAME_B, FLAME_PAL, 338, 188, 8)}</g>'.replace('338, 188', '338, 188'))
    for i, dx in enumerate((350, 366, 380, 358)):
        b.append(f'<g class="rise" style="animation-duration:{2+i*.5}s;animation-delay:{i*.6:.1f}s"><rect x="{dx}" y="190" width="4" height="4" fill="#ffd27a"/></g>')
    # characters
    b.append(hero(236, GY - 14 * 4, 4, bob=False, walking=False))
    b.append(f'<g class="slow">{sprite(FOX, FOX_PAL, 420, GY - 20, 4, flip=True)}</g>')
    b.append(txt(40, 64, "THANKS FOR STOPPING BY.", 34, '#ffffff', stroke='#070a1f'))
    b.append(txt(40, 96, "my pinned repositories are just below.", 16, '#ffd27a', weight="normal", stroke='#070a1f'))
    css = "@keyframes peek4{0%,40%{transform:translateX(0)}41%,70%{transform:translateX(52px)}71%,100%{transform:translateX(0)}}"
    return svg(W, H, ''.join(b), css)


if __name__ == "__main__":
    for name, fn in (("hero", hero_scene), ("night-coding", night_scene), ("now-playing", music_scene),
                     ("stargazing", stars_scene), ("campfire", camp_scene)):
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", name)
