"""Draws assets/contrib.svg, an animated yearly bonsai of your public GitHub contribution calendar."""
import re, urllib.request

import datetime, math, random

USER = "Dinuja-Ransara"
GOAL = 500  # contributions needed for a full tree by 31 December
today = datetime.date.today()
year = today.year
req = urllib.request.Request(f"https://github.com/users/{USER}/contributions?from={year}-01-01&to={year}-12-31", headers={"X-Requested-With": "XMLHttpRequest", "User-Agent": "profile-readme"})
html = urllib.request.urlopen(req, timeout=30).read().decode()

counts = {}
for cid, text in re.findall(r'<tool-tip[^>]*for="(contribution-day-component-\d+-\d+)"[^>]*>\s*([^<]+)', html):
    m = re.match(r"([\d,]+) contribution", text)
    counts[cid] = int(m[1].replace(",", "")) if m else 0
days = []
for tag in re.findall(r'<td[^>]*data-date="[^>]*>', html):
    a = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
    d, w = map(int, a["id"].split("-")[-2:])
    days.append((a["data-date"], w, d, counts.get(a["id"], 0)))
if not days:
    raise SystemExit("GitHub page layout changed: no days found, keeping the old image")
days = sorted(t for t in days if str(year) + "-01-01" <= t[0] <= today.isoformat())
if not days:
    raise SystemExit("No days found, keeping the old image")
total = sum(c for *_, c in days)
grow = min(1, total / GOAL)
peak = max(c for *_, c in days) or 1
r = random.Random(year)

# trunk and branches: grey underneath, real wood colour rises from the soil as you work
limbs = [("M610 560C700 520 690 440 590 420S500 360 540 310S610 260 600 220", 62),
         ("M560 300C620 265 660 300 730 335", 24), ("M548 320C510 270 470 260 420 245", 24),
         ("M592 250C630 200 660 190 690 185", 18)]
def wood(colours):
    return "".join(f'<path d="{d}" fill="none" stroke="{colours[0]}" stroke-width="{w}" stroke-linecap="round"/>'
                   f'<path d="{d}" fill="none" stroke="{colours[1]}" stroke-width="{w*.35:.0f}" stroke-linecap="round" transform="translate(-6 0)"/>' for d, w in limbs)
level = 565 - 385 * grow
art = wood(("#4a4d52", "#60646a")) + f'<clipPath id="rise"><rect x="300" y="{level:.0f}" width="600" height="400"/></clipPath><g clip-path="url(#rise)">{wood(("#6b4a32", "#d8bc8a"))}</g>'

# foliage pads, filled with needle tufts from the lowest pad upwards
pads = [(735, 335, 120, 55), (800, 300, 75, 40), (420, 235, 125, 55), (700, 180, 100, 48), (500, 165, 120, 62), (610, 135, 135, 70)]
tufts = []
for i, (px, py, rx, ry) in enumerate(pads):
    one = []
    for _ in range(int(rx * ry / 34)):
        an, d = r.uniform(0, 6.283), math.sqrt(r.random())
        one.append((i, px + math.cos(an) * d * rx, py + math.sin(an) * d * ry * (1 if math.sin(an) < 0 else .55)))
    tufts += sorted(one, key=lambda t: -t[2])
alive = int(len(tufts) * grow)
greens, greys = ["#1f4d2b", "#2f6b37", "#468a43", "#69a84f"], ["#383b40", "#44474d", "#515459", "#5e6167"]
leaves = [[] for _ in pads]
for n, (i, x, y) in enumerate(tufts):
    px, py, rx, ry = pads[i]
    tone = min(3, max(0, int((py + ry - y) / (2 * ry) * 4 + r.uniform(-.8, .8))))
    colour = (greens if n < alive else greys)[tone]
    spikes = "".join(f"M{x:.0f} {y:.0f}l{math.cos(k)*11:.0f} {math.sin(k)*9:.0f}" for k in (-2.9, -2.2, -1.57, -.9, -.2))
    leaves[i].append(f'<path d="{spikes}" stroke="{colour}" stroke-width="3" stroke-linecap="round"/>')
art += "".join(f'<g class="sway" style="animation-delay:-{i*1.1}s">{"".join(v)}</g>' for i, v in enumerate(leaves))

# pot and soil
art += ('<ellipse cx="600" cy="668" rx="300" ry="14" fill="#000" opacity=".5"/>'
        '<path d="M345 566H855L825 638Q815 658 790 658H410Q385 658 375 638Z" fill="#5a3a34"/><rect x="332" y="552" width="536" height="20" rx="10" fill="#7a5048"/>'
        '<ellipse cx="600" cy="553" rx="245" ry="13" fill="#2c3a1c"/><path d="M560 556Q600 520 660 556Z" fill="#6b4a32"/>')

# detail: bark grain, moss, blossoms earned by progress, falling leaves
art += "".join(f'<path d="{d}" fill="none" stroke="#3b2a1e" stroke-width="2" stroke-dasharray="26 14 8 20" opacity=".6" transform="translate({k} 0)"/>' for d, w in limbs for k in (-w//4, w//6, w//3))
art += "".join(f'<circle cx="{r.uniform(375,825):.0f}" cy="{r.uniform(546,560):.0f}" r="{r.uniform(3,9):.0f}" fill="{r.choice(["#3d5226","#536b2f","#6d7f3a"])}"/>' for _ in range(90))
for i, x, y in r.sample(tufts[:alive], min(alive, total // 12)):
    art += f'<circle class="b" style="animation-delay:-{r.uniform(0,4):.1f}s" cx="{x:.0f}" cy="{y:.0f}" r="4.5" fill="#e8b4bc"/>'
if alive:
    for k, (i, x, y) in enumerate(r.sample(tufts[:alive], min(alive, 10))):
        art += f'<g class="f" style="animation-delay:{k*.9:.1f}s"><ellipse cx="{x:.0f}" cy="{y:.0f}" rx="6" ry="3" fill="#8fae7e"/></g>'

# contribution graph below, with energy flowing up from recent working days into the tree
first = datetime.date(year, 1, 1)
offset = (first.weekday() + 1) % 7
cols = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
done = {t[0]: t[3] for t in days}
grid, lit = "", []
for n in range((datetime.date(year, 12, 31) - first).days + 1):
    day = first + datetime.timedelta(n)
    w, d = divmod(n + offset, 7)
    x, y = 44 + w * 21, 718 + d * 21
    c = done.get(day.isoformat(), 0)
    lv = 0 if not c else min(4, 1 + int((c / peak) ** .5 * 3.99))
    grid += f'<rect x="{x}" y="{y}" width="16" height="16" rx="3" fill="{cols[lv]}"/>'
    if c:
        lit.append((x + 8, y + 8))
    if day.day == 1:
        grid += f'<text x="{x}" y="706" font-size="14" fill="#8b949e">{day:%b}</text>'
flow = "".join(f'<circle r="4" fill="#e6dcae" opacity="0"><animateMotion dur="3.5s" begin="{i*.25:.2f}s" repeatCount="indefinite" path="M{x} {y}C{x} 610 600 660 600 540"/>'
               f'<animate attributeName="opacity" values="0;1;1;0" dur="3.5s" begin="{i*.25:.2f}s" repeatCount="indefinite"/></circle>' for i, (x, y) in enumerate(lit[-14:]))

status = "Fully grown. You did it." if grow == 1 else f"{GOAL - total} contributions to a full tree, {(datetime.date(year, 12, 31) - today).days} days left"
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="900" viewBox="0 0 1200 900" role="img" aria-label="Bonsai {grow:.0%} grown in {year}" font-family="Segoe UI,Arial,sans-serif">'
       '<style>.b{animation:b 4s ease-in-out infinite}@keyframes b{50%{opacity:.35}}.f{opacity:0;animation:f 9s linear infinite}@keyframes f{10%{opacity:1}90%{opacity:.8}100%{transform:translate(-60px,260px);opacity:0}}.sway{animation:s 6s ease-in-out infinite}@keyframes s{50%{transform:translate(3px,-2px)}}@media (prefers-reduced-motion:reduce){*{animation:none!important}circle{display:none}}</style>'
       f'<rect width="1200" height="900" rx="24" fill="#0d1117"/><circle cx="600" cy="300" r="280" fill="#e6e2d3" opacity=".045"/><circle cx="600" cy="300" r="220" fill="#e6e2d3" opacity=".035"/><text x="44" y="70" font-size="44" font-weight="800" fill="#fff">{year} Bonsai</text>'
       f'<text x="44" y="102" font-size="18" fill="#8b949e">{status}</text><text x="1156" y="78" text-anchor="end" font-size="56" font-weight="900" fill="#39d353">{grow:.0%}</text>'
       f'<text x="1156" y="106" text-anchor="end" font-size="18" fill="#8b949e">{total} of {GOAL} contributions</text>{art}{grid}{flow}</svg>')
open("assets/contrib.svg", "w").write(svg)
print(total, grow)
