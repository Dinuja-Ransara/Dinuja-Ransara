"""Draws assets/contrib.svg, an animated 3D skyline of your public GitHub contribution calendar."""
import re, urllib.request

USER = "Dinuja-Ransara"
req = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"X-Requested-With": "XMLHttpRequest", "User-Agent": "profile-readme"})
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
days.sort()

total = re.search(r"([\d,]+)\s+contributions?\s+in the last year", html)
total = total[1] if total else str(sum(c for *_, c in days))
best_run = run = 0
for *_, c in days:
    run = run + 1 if c else 0
    best_run = max(best_run, run)
peak = max(c for *_, c in days) or 1

def shade(colour, f):
    return "#" + "".join(f"{int(int(colour[i:i+2], 16) * f):02x}" for i in (1, 3, 5))

blocks = ""
for date, w, d, c in sorted(days, key=lambda t: (t[1] + t[2], t[2])):
    x, y = 190 + (w - d) * 16, 190 + (w + d) * 7.6
    h = 3 + (c / peak) ** 0.55 * 95 if c else 3
    top = "#1d211b" if not c else ["#2f5a12", "#4f8c17", "#71BF19", "#c3f53c"][min(3, int((c / peak) ** 0.5 * 4))]
    block = (f'<path fill="{shade(top, .45)}" d="M{x-14} {y}v{-h}l14 7v{h}z"/>'
             f'<path fill="{shade(top, .7)}" d="M{x+14} {y}v{-h}l-14 7v{h}z"/>'
             f'<path fill="{top}" d="M{x} {y-h-7}l14 7l-14 7l-14 -7z"/>')
    if c:
        block = f'<g class="up" style="animation-delay:{w*.035:.2f}s"><g class="glow" style="animation-delay:{w*.11:.2f}s">{block}</g></g>'
    blocks += block

stats = ""
for i, (value, label) in enumerate([(total, "contributions this year"), (sum(1 for *_, c in days if c), "active days"), (best_run, "day longest streak"), (peak, "best single day")]):
    y = 80 + i * 74
    stats += (f'<text x="1150" y="{y}" text-anchor="end" font-size="34" font-weight="800" fill="#71BF19">{value}</text>'
              f'<text x="1150" y="{y+22}" text-anchor="end" font-size="15" fill="#a6a6a6">{label}</text>')

css = (".up{animation:up 1s cubic-bezier(.2,1.4,.4,1) both}@keyframes up{from{opacity:0;transform:translateY(-40px)}}"
       ".glow{animation:glow 6s infinite}@keyframes glow{0%,16%,100%{filter:brightness(1)}8%{filter:brightness(1.9)}}"
       "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="720" viewBox="0 0 1200 720" role="img" aria-label="{total} contributions in the last year" font-family="Segoe UI,Arial,sans-serif">'
       f'<style>{css}</style><rect width="1200" height="720" rx="20" fill="#0D0D0D"/>'
       f'<text x="44" y="56" font-size="28" font-weight="800" fill="#fff">Contribution skyline</text>'
       f'<text x="44" y="82" font-size="14" fill="#a6a6a6">{days[0][0]} to {days[-1][0]}</text>{blocks}{stats}</svg>')
open("assets/contrib.svg", "w").write(svg)
