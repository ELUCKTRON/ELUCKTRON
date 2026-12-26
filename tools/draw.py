"""Draws the pictures of the profile README. Python only, nothing to install.

  python tools/draw.py            hero, button, wins and project cards  -> assets/
  python tools/draw.py tour SHOTS DIR   a walk through the website, from screenshots -> DIR/tour.svg
  python tools/draw.py stats DIR  the GitHub year from the live API     -> DIR/stats.svg  (needs GITHUB_TOKEN)

Text is drawn as shapes from tools/glyphs.json (Hubot Sans, Mona Sans and Martian Mono, SIL Open Font License),
so the pictures look the same everywhere and load nothing from other sites.
"""
import base64, html, json, math, os, random, sys, urllib.request
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'assets'
GLYPHS = json.loads((HERE / 'glyphs.json').read_text(encoding='utf-8'))

# ---------------------------------------------------------------- content
NAME = 'Saeed Khanloo'
PHRASES = ['Small AIs, smart sensors, helpful robots.', 'Full-stack developer, backend-leaning.',
           '3D vision, from phone photos to point clouds.', '1st place, EIT Food Challenge Labs 2026.']
STUDY = ['MSc Autonomous Systems and Intelligent Robots', 'EIT Digital: ELTE Budapest, then KTH Stockholm']
OPEN = 'Open to part-time R&D in Budapest and Stockholm'
WINS = [
    dict(file='win-1', place='1st place', metal='gold', event='EIT Food Challenge Labs Hungary 2026', name='FridgeMate',
         lines=['Design for a clip-on camera that logs', 'what goes in and out of any fridge.'], part='I designed the device and its camera pipeline.'),
    dict(file='win-2', place='2nd place', metal='silver', event='EIT Water CLICK BLUE 2026, Vienna', name='BluPest',
         lines=['A community-run green floating space', 'on Danube pontoons in Budapest.'], part='I made the canvas and the business plan.')]
PROJECTS = [
    dict(file='3d-reconstruction', title='3D Reconstruction', lines=['Turns a handful of overlapping phone photos', 'into one coloured point cloud.'], tags=['Python', 'NumPy', 'OpenCV', 'RANSAC']),
    dict(file='what2wear', title='What2Wear', lines=['Suggests outfits from your own wardrobe.', 'The model proposes, the code validates.'], tags=['FastAPI', 'React', 'PostgreSQL', 'Docker']),
    dict(file='elte-cybersec-portal', title='ELTE Cybersecurity Lab', lines=["The lab's public website, built so a visitor", 'can learn from it.'], tags=['React', 'TypeScript', 'GitHub Actions']),
    dict(file='arena-battle-sim', title='Arena Battle Sim', lines=['A real-time arena where every character', 'runs on its own schedule.'], tags=['Java', 'Swing', 'Flow API']),
    dict(file='process-simulation-ipc', title='Process Simulation', lines=['Two processes that coordinate over pipes', 'with a request and acknowledge handshake.'], tags=['C', 'POSIX', 'Linux']),
    dict(file='learning-management-system', title='Learning Management', lines=['Teacher and student roles, tasks,', 'submissions and grading.'], tags=['Laravel', 'SQLite', 'Tailwind'])]

# ---------------------------------------------------------------- look (the colours of elucktron.github.io)
BG, CARD, LINE, FG, MUTED, GOLD = '#060a1a', '#0d1430', '#26304f', '#eef2ff', '#a9b4d0', '#f2b84b'
EYE, BRAIN, COMPASS, HAND, WHEEL = '#8f80ff', '#43c6ea', '#5fdc9f', '#f2b84b', '#ff6f61'
LIDAR = ['#ff6f61', '#f2b84b', '#5fdc9f', '#43c6ea', '#6f8cff', '#8f80ff']      # near -> far
TAG = {'Python': '#ffd43b', 'NumPy': '#6fb7ff', 'OpenCV': '#ff7a70', 'RANSAC': '#5fdc9f', 'FastAPI': '#2fd6b5', 'React': '#61dafb', 'PostgreSQL': '#7fb0ff',
       'Docker': '#4fb0ff', 'TypeScript': '#6ea8ff', 'GitHub Actions': '#a48bff', 'Java': '#ffa94d', 'Swing': '#ff8f6b', 'Flow API': '#5fdc9f', 'C': '#8fb4ff',
       'POSIX': '#f2b84b', 'Linux': '#ffe066', 'Laravel': '#ff6f61', 'SQLite': '#62b6e8', 'Tailwind': '#43d9e6'}


def width(s, size, font='text', track=0):
    return sum(GLYPHS[font][c][0] / 1000 * size + track * size for c in s)


def text(s, x, y, size, font='text', fill=FG, anchor='start', extra=''):
    """One line of text as a single shape."""
    track = -0.018 if font == 'head' else 0
    x -= {'start': 0, 'middle': .5, 'end': 1}[anchor] * width(s, size, font, track)
    out, k = [], size / 1000
    for c in s:
        adv, d = GLYPHS[font][c]
        if d: out.append(f'<path transform="translate({x:.1f} {y})scale({k:.4g})" d="{d}"/>')
        x += adv * k + track * size
    return f'<g fill="{fill}" {extra}>{"".join(out)}</g>'


def svg(w, h, body, css='', title='', defs=''):
    still = '@media (prefers-reduced-motion:reduce){*{animation:none!important}}'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{html.escape(title, True)}">'
            f'<title>{html.escape(title)}</title><style>{css}{still}</style><defs>{defs}</defs>{body}</svg>\n')


def sky(w, h, r=28):
    """The background of the website: night blue with teal, purple and a little gold light."""
    defs = ''.join(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{cx * w:.0f}" cy="{cy * h:.0f}" r="{q * w:.0f}"><stop stop-color="{c}" stop-opacity="{o}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
                   for i, cx, cy, q, c, o in (('la', .08, .05, .5, '#0b7c9c', .55), ('lb', .95, .3, .5, '#5b35c9', .5), ('lc', .42, 1.1, .4, '#b9812b', .28)))
    defs += f'<clipPath id="card"><rect width="{w}" height="{h}" rx="{r}"/></clipPath>'
    return defs, ''.join(f'<rect width="{w}" height="{h}" fill="{f}"/>' for f in (BG, 'url(#la)', 'url(#lb)', 'url(#lc)')), \
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{r - 1}" fill="none" stroke="{LINE}" stroke-width="2"/>'


def robot():
    """The robot of the website (src/components/pages/home/network/robot), in a 300 by 480 space."""
    dots = [[211, 223, 235], [205, 217, 229, 241], [217, 229]]
    chest = [[(128 + i * 22, y) for y in ys] for i, ys in enumerate(dots)]
    lines = ''.join(f'M{a[0]} {a[1]}L{b[0]} {b[1]}' for i in (0, 1) for a in chest[i] for b in chest[i + 1])
    tube = lambda d: f'<path d="{d}" fill="none" stroke-width="16"/><path d="{d}" fill="none" stroke-width="12" stroke="#111a3a"/>'
    wheel = lambda x: (f'<circle cx="{x}" cy="436" r="25"/><g class="spin" style="transform-origin:{x}px 436px"><circle cx="{x}" cy="436" r="15"/>'
                       f'<path d="M{x} 421v30M{x - 13} 428.5l26 15M{x - 13} 443.5l26-15" stroke-width="1.5"/></g><circle cx="{x}" cy="436" r="4" fill="{WHEEL}" stroke="none"/>')
    return f'''<g fill="url(#skin)" stroke="#a7b3d6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
<ellipse cx="150" cy="463" rx="118" ry="7" stroke="none" fill="#eef2ff" opacity=".1"/>
<g class="hover" stroke-width="1.5"><path d="M232 40l-10-8M268 40l10-8" fill="none"/><ellipse cx="221" cy="28" rx="17" ry="3.5"/><ellipse cx="279" cy="28" rx="17" ry="3.5"/><path d="M238 34h24c8 0 12 4 12 9s-4 9-12 9h-24c-8 0-12-4-12-9s4-9 12-9z"/><circle cx="250" cy="56" r="6.5"/><circle cx="250" cy="56" r="2" fill="{BRAIN}" stroke="none"/></g>
<path d="M92 404h116c14 0 24 9 27 22l1 6a8 8 0 0 1-8 9H72a8 8 0 0 1-8-9l1-6c3-13 13-22 27-22z"/><g stroke="{WHEEL}">{wheel(98)}{wheel(202)}</g>
<path d="M137 340h26l5 64h-36z"/><path d="M135.5 362h29M134 383h32" opacity=".45"/>
<path d="M124 184h52c17 0 29 11 28 27l-7 97c-1.5 21-14 34-33 34h-28c-19 0-31.5-13-33-34l-7-97c-1-16 11-27 28-27z"/><path d="M105 262c28 7 62 7 90 0" opacity=".35"/>
<g stroke="{BRAIN}"><rect x="115" y="196" width="70" height="54" rx="13" fill="{BG}" stroke-width="1.5"/><path class="pulse" d="{lines}" stroke-width=".9" opacity=".7"/><g fill="{BRAIN}" stroke="none">{"".join(f'<circle cx="{x}" cy="{y}" r="2.8"/>' for c in chest for x, y in c)}</g></g>
<g stroke="{COMPASS}"><circle cx="150" cy="298" r="24" fill="{BG}" stroke-width="1.5"/><path d="M150 279v4M150 313v4M131 298h4M165 298h4" stroke-width="1.5"/><path class="needle" d="m160 288-6 14-14 6 6-14z" fill="{COMPASS}" stroke="none"/></g>
<path d="M140 146h20v38h-20z"/><path d="M140 160h20M140 171h20" opacity=".45"/><path d="M90 90h-4a8 8 0 0 0-8 8v14a8 8 0 0 0 8 8h4M210 90h4a8 8 0 0 1 8 8v14a8 8 0 0 1-8 8h-4"/>
<path d="M150 62c44 0 62 14 62 43s-18 44-62 44-62-15-62-44 18-43 62-43z"/><path d="M126 65.5c14 5 34 5 48 0" opacity=".35"/>
<path d="M150 80c36 0 50 7 50 26s-14 27-50 27-50-8-50-27 14-26 50-26z" fill="{BG}" stroke="{EYE}" stroke-width="1.5"/><g class="look"><g class="blink" fill="{EYE}" stroke="none"><rect x="125" y="97" width="11" height="19" rx="5.5"/><rect x="164" y="97" width="11" height="19" rx="5.5"/></g></g>
{tube("M204 212 234 268 224 322")}<circle cx="234" cy="268" r="9"/><path d="M216 325c-7 10-6 20 1 27M233 325c7 10 6 20-1 27" fill="none" stroke-width="3"/><circle cx="204" cy="212" r="13"/>
{tube("M96 212 70 286 40 345")}<circle cx="70" cy="286" r="9"/><circle cx="96" cy="212" r="13"/>
<g stroke="{HAND}" transform="translate(0 24)"><path d="M6 331h54" stroke-width="4"/><path d="M16 297h32v17a13 13 0 0 1-13 13h-6a13 13 0 0 1-13-13z"/><path d="M16 302h-3a6.5 6.5 0 0 0 0 13h3.5" fill="none"/><path class="steam" d="M26 289c-5-5 4-8 0-14M38 289c-5-5 4-8 0-14" fill="none" stroke-width="1.7"/></g></g>'''


SKIN = '<linearGradient id="skin" gradientUnits="userSpaceOnUse" x1="60" y1="40" x2="240" y2="460"><stop stop-color="#24346b"/><stop offset=".55" stop-color="#111a3a"/><stop offset="1" stop-color="#1a2650"/></linearGradient>'
ROBOT_CSS = ('.spin{animation:spin 6s linear infinite}.hover{animation:hover 4s ease-in-out infinite}.pulse{animation:pulse 2.6s ease-in-out infinite}.steam{animation:pulse 3s ease-in-out infinite}'
             '.needle{transform-origin:150px 298px;animation:needle 7s ease-in-out infinite}.blink{transform-origin:150px 106px;animation:blink 5s infinite}.look{animation:look 9s ease-in-out infinite}'
             '@keyframes spin{to{transform:rotate(360deg)}}@keyframes hover{50%{transform:translateY(-9px)}}@keyframes pulse{50%{opacity:.25}}'
             '@keyframes needle{20%{transform:rotate(38deg)}55%{transform:rotate(-24deg)}80%{transform:rotate(12deg)}}@keyframes blink{0%,94%,100%{transform:scaleY(1)}97%{transform:scaleY(.1)}}'
             '@keyframes look{0%,28%,100%{transform:translate(0,0)}36%,60%{transform:translate(-11px,2px)}68%,88%{transform:translate(9px,-2px)}}')


def scan(cx, cy, w, h, rings, squash=.27, step=46):
    """Rings of a LiDAR scan on the floor around the robot, coloured by distance. The light runs outwards."""
    rnd, out = random.Random(7), []
    for r in range(rings):
        rad = 92 + r * step; n = int(26 + r * 13); c = LIDAR[min(len(LIDAR) - 1, int(r / rings * len(LIDAR)))]; dots = []
        for i in range(n):
            a = 2 * math.pi * i / n + r * .13; q = rad + rnd.uniform(-3, 3); x, y = cx + q * math.cos(a), cy + q * math.sin(a) * squash
            if 6 < x < w - 6 and 6 < y < h - 6: dots.append(f'M{x:.0f} {y:.0f}h.01')
        if dots: out.append(f'<path class="ring" style="animation-delay:{r * .22:.2f}s" d="{"".join(dots)}" stroke="{c}" stroke-width="{3.6 + r * .12:.1f}" stroke-linecap="round" fill="none"/>')
    return ''.join(out)


def typed(x, y, size, font='head', fill=FG, anchor='start'):
    """The phrases, typed one after the other. Without motion only the first one shows."""
    n, each = len(PHRASES), 4.2; total = n * each; share = 100 / n; out, css = [], ''
    for i, s in enumerate(PHRASES):
        w = width(s, size, font, -.018); x0 = x - (w / 2 if anchor == 'middle' else 0)
        out.append(f'<g class="say s{i}" style="animation-delay:{i * each:.1f}s">{text(s, x0, y, size, font, fill)}<rect class="caret" x="{x0 + w + 6:.0f}" y="{y - size * .8:.0f}" width="3" height="{size:.0f}" fill="{GOLD}"/></g>')
        if i: css += f'.s{i}{{opacity:0}}'
    css += (f'.say{{animation:say {total:.1f}s infinite both}}@keyframes say{{0%{{opacity:1;clip-path:inset(-20% 100% -40% 0);animation-timing-function:steps(34)}}{share * .34:.1f}%{{opacity:1;clip-path:inset(-20% -4% -40% 0)}}'
            f'{share * .93:.1f}%{{opacity:1;clip-path:inset(-20% -4% -40% 0)}}{share * .985:.1f}%,100%{{opacity:0;clip-path:inset(-20% -4% -40% 0)}}}}.caret{{animation:caret 1s steps(1) infinite}}@keyframes caret{{50%{{opacity:0}}}}')
    return ''.join(out), css


def frame(x, y, w, h, label, c=GOLD):
    """A detection box, like the one on the website."""
    k = 26; d = f'M{x} {y + k}V{y}h{k}M{x + w - k} {y}h{k}v{k}M{x + w} {y + h - k}v{k}h{-k}M{x + k} {y + h}h{-k}v{-k}'
    tw = width(label, 13, 'mono') + 20
    return f'<path class="box" d="{d}" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/><rect x="{x}" y="{y - 32}" width="{tw:.0f}" height="24" rx="6" fill="{c}"/>' + text(label, x + 10, y - 15.5, 13, 'mono', BG)


HERO_CSS = ROBOT_CSS + '.ring{animation:ring 4.4s ease-in-out infinite both}@keyframes ring{0%,100%{opacity:.28}18%{opacity:1}50%{opacity:.4}}.box{animation:pulse 4s ease-in-out infinite}'


def hero():
    w, h = 1200, 470; defs, back, edge = sky(w, h); say, css = typed(64, 246, 30)
    defs += '<linearGradient id="f"><stop offset=".34" stop-color="#fff" stop-opacity=".1"/><stop offset=".62" stop-color="#fff"/></linearGradient><mask id="fade"><rect width="1200" height="470" fill="url(#f)"/></mask>'
    body = f'<g clip-path="url(#card)">{back}<g mask="url(#fade)">{scan(960, 414, w, h, 19)}</g><g transform="translate(822 48) scale(.86)">{robot()}</g></g>' + frame(792, 66, 330, 384, 'helpful robot: in progress')
    body += text("Hello, I'm", 66, 100, 19, 'mono', GOLD) + text(NAME, 62, 180, 78, 'head') + say
    body += text(STUDY[0], 64, 302, 20.5, 'bold', FG) + text(STUDY[1], 64, 333, 19, 'text', MUTED)
    body += f'<circle class="pulse" cx="71" cy="382" r="6" fill="{COMPASS}"/>' + text(OPEN, 88, 388.5, 18.5, 'bold', COMPASS)
    return svg(w, h, body + edge, HERO_CSS + css, f'{NAME}. {PHRASES[0]} {STUDY[0]}, {STUDY[1]}. {OPEN}.', defs + SKIN)


def hero_phone():
    w, h = 640, 860; defs, back, edge = sky(w, h, 36); say, css = typed(320, 214, 26, anchor='middle')
    body = f'<g clip-path="url(#card)">{back}{scan(320, 800, w, h, 13, step=40)}<g transform="translate(170 392) scale(.92)">{robot()}</g></g>'
    body += text("Hello, I'm", 320, 76, 22, 'mono', GOLD, 'middle') + text(NAME, 320, 150, 74, 'head', FG, 'middle') + say
    body += text('MSc Autonomous Systems', 320, 276, 26, 'bold', FG, 'middle') + text('and Intelligent Robots', 320, 310, 26, 'bold', FG, 'middle')
    body += text('EIT Digital: ELTE, then KTH', 320, 348, 23, 'text', MUTED, 'middle')
    return svg(w, h, body + edge, HERO_CSS + css, f'{NAME}. {PHRASES[0]} {STUDY[0]}, {STUDY[1]}.', defs + SKIN)


def button():
    w, h = 470, 84; label = 'Visit my website'
    defs = ('<linearGradient id="b"><stop stop-color="#6d3fe0"/><stop offset=".5" stop-color="#2563eb"/><stop offset="1" stop-color="#0b7a96"/></linearGradient>'
            '<linearGradient id="s"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="c"><rect x="6" y="6" width="{w - 12}" height="{h - 12}" rx="36"/></clipPath>')
    css = '.shine{animation:shine 4s ease-in-out infinite}@keyframes shine{0%{transform:translateX(-160px)}60%,100%{transform:translateX(620px)}}.glow{animation:pulse 2.6s ease-in-out infinite}@keyframes pulse{50%{opacity:.35}}.go{animation:go 1.6s ease-in-out infinite}@keyframes go{50%{transform:translateX(6px)}}'
    globe = '<g fill="none" stroke="#fff" stroke-width="2.6" transform="translate(58 42)"><circle r="16"/><ellipse rx="7" ry="16"/><path d="M-16 0h32M-13.6-8.5h27.2M-13.6 8.5h27.2"/></g>'
    body = (f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="url(#b)"/><rect class="shine" x="0" y="0" width="120" height="{h}" fill="url(#s)" transform="skewX(-18)"/></g>'
            f'<rect class="glow" x="5" y="5" width="{w - 10}" height="{h - 10}" rx="37" fill="none" stroke="{GOLD}" stroke-width="3"/>{globe}' + text(label, 94, 53, 31, 'head', '#fff')
            + '<path class="go" d="M394 42h28M411 31l11 11-11 11" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>')
    return svg(w, h, body, css, 'Visit my website, elucktron.github.io', defs)


def win(d):
    w, h = 600, 300; defs, back, edge = sky(w, h, 24); m = {'gold': ('#ffe08a', '#f2b84b', '#a8700f'), 'silver': ('#f4f7ff', '#b9c4de', '#6b7899')}[d['metal']]
    defs += f'<linearGradient id="m" x2="0" y2="1"><stop stop-color="{m[0]}"/><stop offset=".5" stop-color="{m[1]}"/><stop offset="1" stop-color="{m[2]}"/></linearGradient>'
    rays = ''.join(f'<path d="M0-74V-92" transform="rotate({a})" stroke="{m[1]}" stroke-width="3" stroke-linecap="round"/>' for a in range(60, 301, 30))
    medal = (f'<g transform="translate(104 150)"><path d="M-30-96l24 52h12l24-52h-20l-10 24-10-24z" fill="{EYE}" opacity=".85" transform="translate(0 -14)"/><g class="rays">{rays}</g><circle r="56" fill="url(#m)"/><circle r="45" fill="none" stroke="{m[2]}" stroke-width="2.5" opacity=".7"/>'
             + text(d['place'][0], 0, 21, 60, 'head', '#2a1c02' if d['metal'] == 'gold' else '#1b2440', 'middle') + '</g>')
    body = f'<g clip-path="url(#card)">{back}</g>{medal}' + text(d['place'], 214, 66, 21, 'mono', m[1]) + text(d['name'], 212, 114, 42, 'head') + text(d['event'], 214, 146, 17.5, 'bold', m[1])
    body += ''.join(text(s, 214, 184 + i * 26, 19, 'text', FG) for i, s in enumerate(d['lines'])) + text(d['part'], 214, 252, 16.5, 'text', MUTED)
    css = '.rays{animation:shine 3s ease-in-out infinite}@keyframes shine{50%{opacity:.3;transform:scale(.95)}}'
    return svg(w, h, body + edge, css, f"{d['place']}, {d['event']}. {d['name']}: {' '.join(d['lines'])} {d['part']}", defs)


def project(d):
    w, h = 600, 490; pic = OUT / 'covers' / f"{d['file']}.jpg"; data = base64.b64encode(pic.read_bytes()).decode()
    defs, back, edge = sky(w, h, 24); defs += '<clipPath id="p"><rect x="16" y="16" width="568" height="300" rx="14"/></clipPath>'
    body = (f'<g clip-path="url(#card)">{back}</g><g clip-path="url(#p)"><rect x="16" y="16" width="568" height="300" fill="#000"/><image href="data:image/jpeg;base64,{data}" x="16" y="16" width="568" height="300" preserveAspectRatio="xMidYMid slice"/></g>'
            f'<rect x="16" y="16" width="568" height="300" rx="14" fill="none" stroke="{LINE}" stroke-width="1.5"/>')
    body += text(d['title'], 28, 360, 30, 'head') + '<path d="M548 350h20M560 341l9 9-9 9" fill="none" stroke="#f2b84b" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    body += ''.join(text(s, 28, 392 + i * 25, 18.5, 'text', MUTED) for i, s in enumerate(d['lines'])); x = 28
    for t in d['tags']:
        tw = width(t, 14.5, 'mono') + 24; c = TAG[t]; body += f'<rect x="{x:.0f}" y="438" width="{tw:.0f}" height="31" rx="15.5" fill="{c}" fill-opacity=".16" stroke="{c}" stroke-opacity=".75" stroke-width="1.5"/>' + text(t, x + 12, 459, 14.5, 'mono', c); x += tw + 10
    return svg(w, h, body + edge, '', f"{d['title']}: {' '.join(d['lines'])} Built with {', '.join(d['tags'])}.", defs)


def footer():
    """Waves of scan dots in the colours of the robot's distance sensor."""
    w, h = 1200, 120; out = []
    for k, c in enumerate(reversed(LIDAR)):
        dots = ''.join(f'M{x} {30 + k * 13 + 11 * math.sin(x / 200 * math.pi + k * .7):.1f}h.01' for x in range(-400, w + 20, 20))
        out.append(f'<path class="wave" style="animation-duration:{16 - k * 1.6:.1f}s" d="{dots}" stroke="{c}" stroke-width="{3.4 + k * .7:.1f}" stroke-linecap="round" fill="none"/>')
    return svg(w, h, ''.join(out), '.wave{animation:wave linear infinite}@keyframes wave{to{transform:translateX(400px)}}', 'Waves of coloured scan dots')


TOUR = [('home', 'Home'), ('network', 'How I got here'), ('projects', 'Projects'), ('cloud', '3D viewer'), ('bsc', 'Education'), ('globe', 'Globe')]


def tour(shots):
    """A browser window that walks through the pages of the website, for the README of that repo."""
    w, h, each = 1200, 800, 3.6; n = len(TOUR); total = n * each; defs, back, edge = sky(w, h); share = 100 / n; pics, tabs, x = '', '', 330
    for i, (f, label) in enumerate(TOUR):
        data = base64.b64encode((shots / f'{f}.jpg').read_bytes()).decode(); late = f'style="animation-delay:{i * each:.1f}s"'
        pics += f'<image class="page{" first" if i == 0 else ""}" {late} href="data:image/jpeg;base64,{data}" x="24" y="76" width="1152" height="700" preserveAspectRatio="xMidYMin slice"/>'
        tw = width(label, 15, 'bold') + 30; c = LIDAR[i]
        tabs += f'<g class="page tab{" first" if i == 0 else ""}" {late}><rect x="{x:.0f}" y="22" width="{tw:.0f}" height="34" rx="17" fill="{c}"/>{text(label, x + 15, 44.5, 15, "bold", BG)}</g>'
        tabs = f'<rect x="{x:.0f}" y="22" width="{tw:.0f}" height="34" rx="17" fill="{c}" fill-opacity=".14" stroke="{c}" stroke-opacity=".7" stroke-width="1.5"/>{text(label, x + 15, 44.5, 15, "bold", c)}' + tabs; x += tw + 12
    defs += '<clipPath id="v"><rect x="24" y="76" width="1152" height="700" rx="16"/></clipPath>'
    dots = ''.join(f'<circle cx="{44 + i * 24}" cy="39" r="7.5" fill="{c}"/>' for i, c in enumerate((WHEEL, GOLD, COMPASS)))
    css = f'.page{{opacity:0;animation:page {total:.1f}s infinite both}}.first{{opacity:1}}@keyframes page{{0%{{opacity:0}}2.5%{{opacity:1}}{share:.2f}%{{opacity:1}}{share + 2.5:.2f}%,100%{{opacity:0}}}}'
    body = f'<g clip-path="url(#card)">{back}</g>{dots}{text("elucktron.github.io", 122, 44.5, 15.5, "mono", FG)}{tabs}<g clip-path="url(#v)">{pics}</g><rect x="24" y="76" width="1152" height="700" rx="16" fill="none" stroke="{LINE}" stroke-width="1.5"/>'
    return svg(w, h, body + edge, css, 'A tour of elucktron.github.io: ' + ', '.join(l for _, l in TOUR), defs)


# ---------------------------------------------------------------- the GitHub year
QUERY = '''query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}
repositories(privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false,first:100){totalCount nodes{name primaryLanguage{name color}}}}}'''


def fetch(user):
    req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': QUERY, 'variables': {'u': user}}).encode(),
                                 {'Authorization': 'bearer ' + os.environ['GITHUB_TOKEN'], 'Content-Type': 'application/json', 'User-Agent': 'profile-readme'})
    with urllib.request.urlopen(req, timeout=30) as r: answer = json.load(r)
    if answer.get('errors'): sys.exit(str(answer['errors']))
    return answer['data']['user']


def stats(u):
    w, h = 1200, 452; defs, back, edge = sky(w, h); cal = u['contributionsCollection']['contributionCalendar']; weeks = cal['weeks'][-53:]; repos = u['repositories']['nodes']
    langs = {}
    for r in repos:
        if r['primaryLanguage']: l = r['primaryLanguage']; langs.setdefault(l['name'], [0, l['color'] or MUTED])[0] += 1
    langs = sorted(langs.items(), key=lambda kv: -kv[1][0]); courses = sum(r['name'].startswith('ELTE-') for r in repos)
    x0, y0, step = 64, 118, 20.3; cells, months, last = '', '', ''; trip = 14
    level = lambda n: '#2a3563' if n == 0 else '#6f8cff' if n < 3 else '#43c6ea' if n < 10 else '#5fdc9f' if n < 30 else GOLD
    names = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
    for i, wk in enumerate(weeks):
        x = x0 + i * step; mon = wk['contributionDays'][0]['date'][5:7]; dots = ''
        ahead = [k['contributionDays'][0]['date'][5:7] for k in weeks[i:i + 3]]
        if mon != last and ahead == [mon] * 3: months += text(names[int(mon) - 1], x - 7, y0 - 18, 13, 'mono', MUTED)
        last = mon
        for d in wk['contributionDays']:
            wd = (date.fromisoformat(d['date']).weekday() + 1) % 7; n = d['contributionCount']
            dots += f'<circle cx="{x:.1f}" cy="{y0 + wd * step:.1f}" r="{5.2 if n == 0 else 7.2}" fill="{level(n)}"/>'
        cells += f'<g class="col" style="animation-delay:{i / len(weeks) * trip * .86 + trip * .04:.2f}s">{dots}</g>'
    end = x0 + len(weeks) * step; floor = y0 + 6 * step + 84
    beam = f'<g class="drive"><path d="M0 {y0 - 12}V{y0 + 6 * step + 12:.0f}" stroke="{GOLD}" stroke-width="2" opacity=".8"/><path d="M-26 {y0 - 12}H0V{y0 + 6 * step + 12:.0f}H-26z" fill="url(#beam)"/><g transform="translate(-26 {floor - 79:.0f}) scale(.17)" style="filter:brightness(1.7)">{robot()}</g></g>'
    defs += SKIN + f'<linearGradient id="beam"><stop stop-color="{GOLD}" stop-opacity="0"/><stop offset="1" stop-color="{GOLD}" stop-opacity=".28"/></linearGradient>'
    body = f'<g clip-path="url(#card)">{back}</g>' + text('My year on GitHub, scanned', 60, 62, 28, 'head') + months + cells + f'<path d="M{x0 - 8} {floor}H{end - 4:.0f}" stroke="{LINE}" stroke-width="2" stroke-dasharray="2 8" stroke-linecap="round"/>' + beam
    lx = 1140 - width('more', 13, 'mono') - 5 * 22 - 4
    body += text('less', lx - 12, 61, 13, 'mono', MUTED, 'end') + ''.join(f'<circle cx="{lx + 4 + i * 22}" cy="56" r="7" fill="{c}"/>' for i, c in enumerate(('#2a3563', '#6f8cff', '#43c6ea', '#5fdc9f', GOLD))) + text('more', 1140, 61, 13, 'mono', MUTED, 'end')
    y = floor + 66; x = 64
    for num, label, c in ((f"{cal['totalContributions']:,}", 'contributions in 12 months', GOLD), (str(u['repositories']['totalCount']), 'public repositories', BRAIN), (str(courses), 'university courses, shared', COMPASS)):
        body += text(num, x, y, 44, 'head', c) + text(label, x, y + 27, 15.5, 'text', MUTED); x += 232
    bx, bw = 770, 370; total = sum(v[0] for _, v in langs[:8]); x = bx; body += f'<clipPath id="bar"><rect x="{bx}" y="{y - 34}" width="{bw}" height="16" rx="8"/></clipPath><g clip-path="url(#bar)">'
    for n, (c, col) in langs[:8]: body += f'<rect x="{x:.1f}" y="{y - 34}" width="{c / total * bw + .5:.1f}" height="16" fill="{col}"/>'; x += c / total * bw
    body += '</g>'; x, yy = bx, y + 3
    for n, (c, col) in langs[:8]:
        n = {'Jupyter Notebook': 'Jupyter', 'Blade': 'Laravel'}.get(n, n); tw = width(n, 13.5, 'mono') + 30
        if x + tw > bx + bw + 6: x = bx; yy += 24
        body += f'<circle cx="{x + 6:.0f}" cy="{yy - 4.5}" r="5" fill="{col}"/>' + text(n, x + 17, yy, 13.5, 'mono', FG); x += tw + 4
    css = ROBOT_CSS + f'.col{{animation:col {trip}s linear infinite}}@keyframes col{{0%{{filter:brightness(1.9)}}6%,100%{{filter:none}}}}.drive{{transform:translateX({end - 14:.0f}px);animation:drive {trip}s linear infinite}}@keyframes drive{{0%{{transform:translateX({x0 - 30}px)}}92%,100%{{transform:translateX({end - 14:.0f}px)}}}}'
    names8 = ', '.join(n for n, _ in langs[:8])
    return svg(w, h, body + edge, css, f"My year on GitHub: {cal['totalContributions']} contributions in 12 months, {u['repositories']['totalCount']} public repositories, {courses} of them university courses. Languages: {names8}.", defs)


def main():
    if sys.argv[1:2] == ['stats']:
        out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
        (out / 'stats.svg').write_text(stats(fetch(os.environ.get('PROFILE', 'ELUCKTRON'))), encoding='utf-8'); print('stats.svg'); return
    if sys.argv[1:2] == ['tour']:
        (Path(sys.argv[3]) / 'tour.svg').write_text(tour(Path(sys.argv[2])), encoding='utf-8'); print('tour.svg'); return
    files = {'hero': hero(), 'hero-phone': hero_phone(), 'visit-website': button(), 'footer': footer(), **{d['file']: win(d) for d in WINS}, **{'project-' + d['file']: project(d) for d in PROJECTS}}
    for n, s in files.items(): (OUT / f'{n}.svg').write_text(s, encoding='utf-8'); print(f'{n}.svg {len(s) // 1024} KB')


if __name__ == '__main__': main()
