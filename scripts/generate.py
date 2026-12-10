"""Draws the live parts of the README: player card, contribution terrain, recent quests.
Uses only the standard library. Env: GH_USER (default: repo owner), GITHUB_TOKEN (optional, avoids rate limits)."""
import html
import json
import math
import os
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from pixel import *
from build_scenes import txt, circle_blocks, clouds

OUT = Path(__file__).resolve().parent.parent / "assets"
USER = os.environ.get("GH_USER") or os.environ.get("GITHUB_REPOSITORY_OWNER") or "D1AZ0W"
TOKEN = os.environ.get("GITHUB_TOKEN")
JOINED_FALLBACK = int(os.environ.get("JOINED_YEAR", "2022"))

LANG_COLORS = {"TypeScript": "#3b82f6", "JavaScript": "#f1e05a", "Python": "#4b8bbe", "PHP": "#8892bf",
               "HTML": "#e34c26", "CSS": "#a259ff", "Lua": "#5b6bff", "C": "#9aa0b4", "C++": "#f34b7d",
               "Java": "#e76f51", "Shell": "#89e051", "Go": "#00add8", "Rust": "#dea584", "Other": "#6b6f8a"}


def fetch(url, headers=None):
    h = {"User-Agent": "readme-generator"}
    h.update(headers or {})
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=25) as r:
        return r.read().decode("utf-8", "replace")


def api(path):
    h = {"Accept": "application/vnd.github+json"}
    if TOKEN:
        h["Authorization"] = "Bearer " + TOKEN
    return json.loads(fetch("https://api.github.com" + path, h))


# ------------------------------------------------------------------ data
def get_repos():
    try:
        repos = api(f"/users/{USER}/repos?per_page=100&sort=pushed")
        if isinstance(repos, list):
            return [dict(name=r["name"], lang=r["language"], stars=r["stargazers_count"], fork=r["fork"],
                         pushed=r["pushed_at"], desc=r.get("description") or "") for r in repos]
    except Exception:
        pass
    out = []  # fallback: read the public repositories page
    for page in (1, 2, 3):
        try:
            h = fetch(f"https://github.com/{USER}?tab=repositories&page={page}")
        except Exception:
            break
        blocks = h.split('itemprop="name codeRepository"')[1:]
        if not blocks:
            break
        for b in blocks:
            m = re.match(r'[^>]*>\s*([^<\s]+)', b)
            lang = re.search(r'programmingLanguage">([^<]+)', b)
            dt = re.search(r'datetime="([^"]+)"', b)
            desc = re.search(r'itemprop="description"[^>]*>\s*([^<]+)', b)
            if m:
                out.append(dict(name=m.group(1), lang=lang.group(1).strip() if lang else None, stars=0,
                                fork='Forked from' in b[:2500], pushed=dt.group(1) if dt else "",
                                desc=desc.group(1).strip() if desc else ""))
    return out


def get_user(repos):
    try:
        u = api(f"/users/{USER}")
        return dict(repos=u["public_repos"], followers=u["followers"], following=u["following"],
                    joined=int(u["created_at"][:4]), hireable=bool(u.get("hireable")))
    except Exception:
        pass
    followers = following = 0
    try:
        h = fetch(f"https://github.com/{USER}")
        nums = re.findall(r'text-bold color-fg-default">([\d,.k]+)</span>', h)
        conv = lambda s: int(float(s[:-1]) * 1000) if s.endswith('k') else int(s.replace(',', ''))
        followers, following = conv(nums[0]), conv(nums[1])
    except Exception:
        pass
    return dict(repos=len(repos), followers=followers, following=following, joined=JOINED_FALLBACK,
                hireable=os.environ.get("HIREABLE", "1") == "1")


def get_contribs():
    h = fetch(f"https://github.com/users/{USER}/contributions")
    flat = h.replace("\n", " ")
    total = int((re.search(r'([\d,]+)\s*contributions\s*in the last year', flat) or [0, "0"])[1].replace(",", ""))
    tips = dict(re.findall(r'for="(contribution-day-component-\d+-\d+)"[^>]*>([^<]*)<', flat))
    weeks = {}
    for m in re.finditer(r'data-date="([\d-]+)"\s+id="(contribution-day-component-(\d+)-(\d+))"', flat):
        date, cid, _, wk = m.group(1), m.group(2), m.group(3), int(m.group(4))
        t = tips.get(cid, "")
        n = int(re.match(r'(\d+)', t).group(1)) if re.match(r'\d+', t) else 0
        w = weeks.setdefault(wk, dict(sum=0, best=(0, date), first=date))
        w["sum"] += n
        if n > w["best"][0]:
            w["best"] = (n, date)
    return total, [weeks[k] for k in sorted(weeks)]


def ago(iso):
    try:
        d = (datetime.now(timezone.utc) - datetime.fromisoformat(iso.replace("Z", "+00:00"))).days
    except Exception:
        return "recently", 9999
    if d <= 0:
        return "today", d
    if d == 1:
        return "yesterday", d
    if d < 45:
        return f"{d} days ago", d
    m = d // 30
    return (f"{m} month ago" if m == 1 else f"{m} months ago"), d


# ------------------------------------------------------------------ pieces
def panel(x, y, w, h, fill="#1d1640", edge="#3a2f73", step=6):
    return (f'<rect x="{x+step}" y="{y}" width="{w-2*step}" height="{h}" fill="{edge}"/>'
            f'<rect x="{x}" y="{y+step}" width="{w}" height="{h-2*step}" fill="{edge}"/>'
            f'<rect x="{x+step}" y="{y+step}" width="{w-2*step}" height="{h-2*step}" fill="{fill}"/>'
            f'<rect x="{x+step}" y="{y+step}" width="{w-2*step}" height="{h-2*step}" fill="{fill}"/>')


def label(x, y, s, color="#5ee7ff"):
    return txt(x, y, s, 12, color)


def medal(x, y, c1, c2, glyph):
    o = [f'<rect x="{x+10}" y="{y}" width="8" height="12" fill="{c2}"/><rect x="{x+22}" y="{y}" width="8" height="12" fill="{c2}"/>']
    o.append(circle_blocks(x + 20 - 3, y + 26 - 3, 3, 6, c1).replace('fill="%s"' % c1, 'fill="%s"' % c1))
    o.append(circle_blocks(x + 20 - 3, y + 26 - 3, 1, 6, "#ffffff55"))
    o.append(txt(x + 20, y + 32, glyph, 14, "#1a1a2e", anchor="middle"))
    return ''.join(o)


def gear(x, y, code, name, c):
    return (f'<rect x="{x}" y="{y}" width="74" height="54" fill="#2a2150"/><rect x="{x}" y="{y}" width="74" height="4" fill="{c}"/>'
            + txt(x + 37, y + 30, code, 22, c, anchor="middle") + txt(x + 37, y + 46, name, 10, "#b9b0e0", weight="normal", anchor="middle"))


# ------------------------------------------------------------------ profile card
def profile_svg(u, repos, total_contribs):
    W, H = 960, 440
    own = [r for r in repos if not r["fork"] and r["name"].lower() != USER.lower()]
    stars = sum(r["stars"] for r in own)
    xp = total_contribs + 10 * u["repos"] + 5 * u["followers"] + 20 * stars
    lvl = max(1, int(math.sqrt(xp)))
    prog = (xp - lvl ** 2) / ((lvl + 1) ** 2 - lvl ** 2)
    years = max(1, datetime.now().year - u["joined"])
    b = [f'<rect width="{W}" height="{H}" fill="#120d2b"/>', panel(0, 0, W, H, "#171236", "#ff6fb5")]
    rng = random.Random(3)
    b.append(stars_(rng))
    b.append(txt(30, 40, "PLAYER STATUS", 18, "#ffffff"))
    st, sc = ("OPEN TO WORK", "#7ee787") if u["hireable"] else ("ONLINE", "#5ee7ff")
    b.append(f'<rect x="{W-210}" y="22" width="180" height="26" fill="#0e0b1f"/><rect class="blink" x="{W-200}" y="31" width="8" height="8" fill="{sc}"/>')
    b.append(txt(W - 184, 41, st, 13, sc))
    # portrait
    b.append('<rect x="30" y="60" width="210" height="190" fill="#0e0b1f"/>')
    b.append(bands(198, 66, 100, ['#2a1856', '#52277a', '#8a3a8c', '#c85d8a', '#f6917d', '#ffcf8b']).replace('x="0"', 'x="36"'))
    b.append(f'<g transform="translate(36,0)">{ridge(192, 250, 190, 60, "#5a3d8f", 2.2, step=6, col=12)}</g>')
    b.append('<rect x="36" y="214" width="198" height="30" fill="#4fb36a"/><rect x="36" y="226" width="198" height="18" fill="#7a4a2e"/>')
    b.append(hero(86, 214 - 14 * 7, 7))
    b.append(f'<g class="bob">{sprite(FOX, FOX_PAL, 160, 214 - 24, 4)}</g>')
    b.append(txt(30, 282, os.environ.get("DISPLAY_NAME", "ANSH").upper(), 24, "#ffffff"))
    b.append(txt(30, 302, "CLASS: FULLSTACK DEV", 12, "#5ee7ff"))
    b.append(txt(30, 320, "SUBCLASS: VISION MAGE", 12, "#ff6fb5"))
    b.append(txt(30, 346, f"LV {lvl}", 20, "#ffd27a"))
    b.append(f'<rect x="96" y="332" width="144" height="14" fill="#0e0b1f"/><rect x="98" y="334" width="{int(140*prog)//4*4}" height="10" fill="#ffd27a"/>')
    b.append(txt(240, 362, f"{xp} XP", 10, "#b9b0e0", weight="normal", anchor="end"))
    # about
    b.append(label(272, 78, "ABOUT ME"))
    about = ["Final-year CSIT student at NCCS,", "Tribhuvan University, Nepal.", "I build fullstack apps with React,",
             "TypeScript & Django, and teach", "computers to see with YOLOv8.", "Next up: Docker. Someday: a game",
             "of my own on Steam. Gamer first."]
    for i, l in enumerate(about):
        b.append(txt(272, 100 + i * 19, l, 14, "#ffffff", weight="normal"))
    # gear
    b.append(label(272, 250, "GEAR"))
    gs = [("RE", "React", "#5ee7ff"), ("TS", "TypeScript", "#3b82f6"), ("PY", "Python", "#ffd866"), ("DJ", "Django", "#7ee787"),
          ("PG", "Postgres", "#8ab4ff"), ("PT", "PyTorch", "#ff8a3d"), ("LX", "Arch Linux", "#b79cff"), ("GT", "Git", "#ff6fb5")]
    for i, (c, n, col) in enumerate(gs):
        b.append(gear(272 + (i % 4) * 82, 262 + (i // 4) * 62, c, n, col))
    # counts
    b.append(label(650, 78, "COUNTS"))
    counts = [("REPOS", u["repos"]), ("FOLLOWERS", u["followers"]), ("CONTRIBS/12M", total_contribs), ("YEARS PLAYED", years)]
    for i, (n, v) in enumerate(counts):
        cx, cy = 650 + (i % 2) * 140, 90 + (i // 2) * 62
        b.append(f'<rect x="{cx}" y="{cy}" width="130" height="54" fill="#2a2150"/>')
        b.append(txt(cx + 10, cy + 30, str(v), 24, "#ffffff"))
        b.append(txt(cx + 10, cy + 46, n, 10, "#b9b0e0", weight="normal"))
    # badges
    b.append(label(650, 236, "BADGES"))
    ms = [("#ffd27a", "#d9731a", "1", "1ST COMMIT"), ("#ff6fb5", "#c23a7e", "N", "NPM PKG"), ("#5ee7ff", "#2a8fa8", "H", "HACKATHON"),
          ("#b79cff", "#7a5cd6", "F", "FELLOW"), ("#7ee787", "#3a9a4a", "S", "SHIPPER")]
    for i, (c1, c2, g, n) in enumerate(ms):
        x = 646 + i * 56
        b.append(medal(x, 248, c1, c2, g))
        b.append(txt(x + 20, 304, n, 8, "#b9b0e0", weight="normal", anchor="middle"))
    b.append(txt(650, 326, "unlocked by shipping, not by grinding", 10, "#8b86a8", weight="normal"))
    # languages
    b.append(label(30, 392, "TOP LANGUAGES  (by repo)"))
    counts_l = {}
    for r in own:
        if r["lang"]:
            counts_l[r["lang"]] = counts_l.get(r["lang"], 0) + 1
    ordered = sorted(counts_l.items(), key=lambda kv: -kv[1])
    top, rest = ordered[:6], sum(v for _, v in ordered[6:])
    if rest:
        top.append(("Other", rest))
    tot = sum(v for _, v in top) or 1
    x = 30
    for name, v in top:
        w = max(8, int(900 * v / tot) // 4 * 4)
        b.append(f'<rect x="{x}" y="400" width="{w}" height="12" fill="{LANG_COLORS.get(name, "#6b6f8a")}"/>')
        x += w
    lx = 30
    for name, v in top:
        b.append(f'<rect x="{lx}" y="420" width="10" height="10" fill="{LANG_COLORS.get(name, "#6b6f8a")}"/>')
        s = f"{name} {round(100*v/tot)}%"
        b.append(txt(lx + 16, 429, s, 11, "#ffffff", weight="normal"))
        lx += 16 + 7 * len(s) + 18
    return svg(W, H, ''.join(b))


def stars_(rng):
    return stars(rng, 16, 20, 940, 10, 60, colors=("#ffffff", "#b79cff"))


# ------------------------------------------------------------------ terrain
def terrain_svg(total, weeks):
    W, H, BASE = 960, 330, 282
    CW, X0, BS = 16, 56, 10
    sums = [w["sum"] for w in weeks]
    mx = max(sums) if sums and max(sums) > 0 else 1
    rng = random.Random(13)
    b = [bands(W, 0, BASE, ['#120d2b', '#1a1240', '#26194f', '#3a2266', '#5a2c78', '#8a3a8c']), stars(rng, 26, 0, 940, 50, 150),
         circle_blocks(470, 96, 3, 8, '#fff4c2'),
         clouds([(70, 5, 70, 0, .22), (110, 4, 90, -40, .2)])]
    b.append(txt(30, 36, "CONTRIBUTION TERRAIN", 16, "#ffffff"))
    b.append(txt(30, 56, f"{total} contributions in the last year. taller = busier week.", 12, "#ffd27a", weight="normal"))
    peak_i = sums.index(max(sums)) if sums else 0
    peak_top = None
    for i, w in enumerate(weeks):
        n = 0 if w["sum"] == 0 else 1 + round(9 * math.sqrt(w["sum"] / mx))
        total_blocks = 2 + n
        x = X0 + i * CW
        top = BASE - total_blocks * BS
        if i == peak_i:
            peak_top = (x, top)
        b.append(f'<rect x="{x}" y="{top}" width="{CW}" height="{BS}" fill="#4fb36a"/>')
        b.append(f'<rect x="{x}" y="{top}" width="{CW}" height="3" fill="#6fd68a"/>')
        rem = total_blocks - 1
        dirt = min(2, rem)
        b.append(f'<rect x="{x}" y="{top+BS}" width="{CW}" height="{dirt*BS}" fill="#7a4a2e"/>')
        if rem > dirt:
            sh = (rem - dirt) * BS
            b.append(f'<rect x="{x}" y="{top+BS+dirt*BS}" width="{CW}" height="{sh}" fill="#6b6f8a"/>')
            for k in range(0, rem - dirt, 2):
                b.append(f'<rect x="{x}" y="{top+BS+dirt*BS+k*BS}" width="{CW}" height="{BS}" fill="#5d6180"/>')
        if w["sum"] >= mx * 0.6 and w["sum"] > 0:  # glowing ore on the tallest columns
            b.append(f'<rect class="tw" x="{x+4}" y="{top+BS*3+2}" width="8" height="6" fill="#5ee7ff" style="animation-delay:{(i%5)*.4}s"/>')
    b.append(f'<rect x="0" y="{BASE}" width="{W}" height="{H-BASE}" fill="#0e0b1f"/>')
    last_m = None
    for i, w in enumerate(weeks):
        m = w["first"][5:7]
        if m != last_m:
            name = datetime.strptime(w["first"], "%Y-%m-%d").strftime("%b").upper()
            b.append(txt(X0 + i * CW, BASE + 18, name, 10, "#8b86a8", weight="normal"))
            last_m = m
    if peak_top and mx > 0:
        px, py = peak_top
        b.append(hero(px - 6, py - 14 * 3, 3, bob=False, walking=False))
        b.append(f'<rect x="{px+14}" y="{py-72}" width="3" height="48" fill="#e9dcff"/>')
        b.append(f'<g class="wave"><rect x="{px+17}" y="{py-72}" width="22" height="14" fill="#ff6fb5"/></g>')
        d = datetime.strptime(weeks[peak_i]["first"], "%Y-%m-%d").strftime("%b %d")
        near_edge = px > W - 320
        lx, anc = (px - 18, "end") if near_edge else (px + 50, "start")
        b.append(txt(lx, py - 52, f"PEAK WEEK: {weeks[peak_i]['sum']} contributions", 13, "#ffd27a", anchor=anc))
        b.append(txt(lx, py - 36, f"week of {d}. the summit.", 11, "#ffffff", weight="normal", anchor=anc))
    return svg(W, H, ''.join(b))


# ------------------------------------------------------------------ recent quests
def recent_svg(repos):
    W, H = 960, 190
    own = [r for r in repos if not r["fork"] and r["name"].lower() != USER.lower()][:4]
    b = [f'<rect width="{W}" height="{H}" fill="#120d2b"/>', panel(0, 0, W, H, "#171236", "#5ee7ff")]
    b.append(txt(30, 40, "RECENT QUESTS", 18, "#ffffff"))
    b.append(txt(W - 30, 40, "latest pushes, straight from GitHub", 12, "#8b86a8", weight="normal", anchor="end"))
    cw, gap = 207, 16
    for i, r in enumerate(own):
        x = 30 + i * (cw + gap)
        when, d = ago(r["pushed"])
        tag, tc = ("ACTIVE", "#7ee787") if d <= 14 else (("RECENT", "#ffd27a") if d <= 90 else ("DONE", "#8b86a8"))
        b.append(f'<rect x="{x}" y="62" width="{cw}" height="102" fill="#2a2150"/><rect x="{x}" y="62" width="{cw}" height="4" fill="{tc}"/>')
        b.append(txt(x + 12, 90, tag, 10, tc))
        name = r["name"] if len(r["name"]) <= 20 else r["name"][:19] + "…"
        b.append(txt(x + 12, 114, name, 15, "#ffffff"))
        if r["lang"]:
            b.append(f'<rect x="{x+12}" y="128" width="10" height="10" fill="{LANG_COLORS.get(r["lang"], "#6b6f8a")}"/>')
            b.append(txt(x + 28, 137, r["lang"], 12, "#ffffff", weight="normal"))
        b.append(txt(x + 12, 156, f"updated {when}", 11, "#b9b0e0", weight="normal"))
        if r["stars"]:
            b.append(txt(x + cw - 12, 137, f"* {r['stars']}", 12, "#ffd27a", anchor="end"))
    return svg(W, H, ''.join(b))


def main():
    repos = get_repos()
    user = get_user(repos)
    total, weeks = get_contribs()
    (OUT / "profile.svg").write_text(profile_svg(user, repos, total), encoding="utf-8")
    (OUT / "terrain.svg").write_text(terrain_svg(total, weeks), encoding="utf-8")
    (OUT / "recent.svg").write_text(recent_svg(repos), encoding="utf-8")
    print(f"user={user} repos={len(repos)} contribs={total} weeks={len(weeks)}")


if __name__ == "__main__":
    main()
