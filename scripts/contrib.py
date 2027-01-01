"""Draws assets/contrib.svg (live bonsai garden) and assets/garden-YEAR.svg (finished year, to share)."""
import datetime, math, os, random, re, sys, urllib.request

USER = "Dinuja-Ransara"
ORANGE, BG, PANEL, MUTED = "#FF8A1E", "#170D08", "#22130B", "#B59C8A"
# name, total to START, total to FINISH, style. Each tree counts from 0 after the one before is complete.
TREES = [("Twisted Juniper", 0, 100, "juniper"), ("Cascade Sakura", 100, 300, "sakura"), ("Coral Azalea", 300, 650, "azalea"),
         ("Mountain Pine", 650, 1200, "pine"), ("Stone Garden Elm", 1200, 2000, "elm")]
LEAVES = {"juniper": ["#1F3D17", "#356024", "#548532", "#84AE4B"], "sakura": ["#D4728F", "#EE9DB4", "#F9C9D6", "#FFEAF0"],
          "azalea": ["#B93F4C", "#E0606A", "#F2888A", "#FFB3AE"], "pine": ["#23401A", "#3F6B25", "#679A31", "#9CC548"],
          "elm": ["#1D4420", "#2F6B2C", "#4B8F37", "#7DB653"]}
SHAPES = {"juniper": "M0 6C-7 3-6-5 0-8C6-5 7 3 0 6Z",
          "sakura": "M0 0C-5-4-4-10-1-8L0-7L1-8C4-10 5-4 0 0C6-4 11 0 7 2C10 5 5 9 0 0C-5 9-10 5-7 2C-11 0-6-4 0 0Z",
          "azalea": "M0-9Q5-7 2-2Q10-6 8 1Q10 7 2 3Q3 10-2 8Q-5 7-2 3Q-10 7-9 1Q-9-5-2-2Q-5-8 0-9Z",
          "pine": "M0 6L-10-3L-2 2L-8-9L0 0L-1-12L2 0L8-10L2 2L11-4Z", "elm": "M-11 2Q-3-7 10-3Q2 7-11 2Z"}
DEFS = "".join(f'<path id="{k}{i}" d="{SHAPES[k]}" fill="{c}"/>' for k, v in LEAVES.items() for i, c in enumerate(v)) + (
    "".join(f'<linearGradient id="{n}" x1="0" x2="1"><stop stop-color="{a}"/><stop offset=".45" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient>'
            for n, a, b, c in [("bark", "#2E1C12", "#7A573A", "#3A2416"), ("pale", "#77644F", "#E4D6C0", "#8A745C"), ("grey", "#33302C", "#8C8378", "#443E37"),
                               ("clay", "#6E3620", "#B8653F", "#5C2C19"), ("cream", "#B9AD98", "#F4EDDF", "#A89B85"), ("stone", "#5E605C", "#B9BBB2", "#6C6E68")]) +
    '<linearGradient id="pot" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#54606E"/><stop offset="1" stop-color="#171D27"/></linearGradient>'
    f'<radialGradient id="sun"><stop stop-color="{ORANGE}" stop-opacity=".5"/><stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/></radialGradient>')

def limb(p, w0, w1, wood="bark"):
    """Tapered, ridged wood along a cubic bezier."""
    def at(t, i): u = 1 - t; return u*u*u*p[0][i] + 3*u*u*t*p[1][i] + 3*u*t*t*p[2][i] + t*t*t*p[3][i]
    L, R, M = [], [], []
    for n in range(21):
        t = n / 20
        x, y = at(t, 0), at(t, 1)
        dx, dy = at(min(1, t+.01), 0) - at(max(0, t-.01), 0), at(min(1, t+.01), 1) - at(max(0, t-.01), 1)
        d = math.hypot(dx, dy) or 1
        w = (w0 + (w1 - w0) * t) / 2 + math.sin(n * 1.9) * w0 * .025
        nx, ny = -dy / d * w, dx / d * w
        L.append(f"{x+nx:.1f} {y+ny:.1f}"); R.insert(0, f"{x-nx:.1f} {y-ny:.1f}"); M.append(f"{x+nx*.35:.1f} {y+ny*.35:.1f}")
    return (f'<path d="M{"L".join(L+R)}Z" fill="url(#{wood})"/>'
            f'<path d="M{"L".join(M)}" fill="none" stroke="#2C1A0F" stroke-width="{max(1, w0*.05):.1f}" stroke-dasharray="17 9 5 11" opacity=".7"/>')

def pad(kind, x, y, rx, ry, grow, density, r, i):
    """One foliage cloud that sways on its own."""
    twigs = "".join(f'<path d="M{x:.0f} {y+ry*.4:.0f}q{r.uniform(-20,20):.0f} -14 {r.uniform(-rx,rx)*.85:.0f} {r.uniform(-ry,ry*.2):.0f}" stroke="#5B3C25" stroke-width="2.5" fill="none"/>' for _ in range(6))
    pts = []
    for _ in range(int(rx * ry / 30 * density * grow)):
        a, d = r.uniform(0, 6.283), math.sqrt(r.random())
        pts.append((x + math.cos(a)*d*rx, y + math.sin(a)*d*ry*(1 if math.sin(a) < 0 else .55)))
    pts.sort(key=lambda q: -q[1])  # dark underside first, lit crown last
    out = ""
    for px, py in pts:
        tone = min(3, max(0, int((y + ry*.6 - py) / (ry*1.6) * 4 + r.uniform(-.9, .9))))
        out += f'<use href="#{kind}{tone}" transform="translate({px:.0f} {py:.0f}) rotate({r.randint(-60,60)}) scale({r.uniform(.75,1.25):.2f})"/>'
    return f'<g class="w" style="transform-origin:{x:.0f}px {y+ry*.5:.0f}px;animation-delay:-{i*.7:.1f}s">{twigs}{out}</g>'

# wood: (bezier points, start width, end width). pads: (x, y, radius x, radius y)
DESIGNS = {
 "juniper": ("pale", [([(80,0),(-190,-50),(110,-110),(30,-190)],74,34), ([(30,-190),(-30,-250),(40,-290),(0,-360)],34,8),
                      ([(30,-190),(-40,-230),(-100,-210),(-200,-235)],24,4), ([(20,-215),(80,-260),(130,-225),(220,-215)],24,4), ([(10,-255),(-40,-290),(-60,-290),(-100,-300)],14,4)],
             [(-200,-245,80,34),(-110,-305,85,40),(0,-370,110,50),(100,-300,80,38),(180,-240,80,36),(235,-195,52,26)]),
 "sakura": ("grey", [([(-190,-35),(-110,-70),(-80,-100),(0,-150)],50,30), ([(0,-150),(80,-210),(150,-120),(270,-70)],30,3),
                     ([(-130,-60),(-60,-150),(-130,-170),(-90,-250)],32,8), ([(-90,-200),(-20,-220),(0,-260),(60,-285)],15,3)],
            [(-140,-255,75,45),(-70,-290,80,48),(10,-300,85,48),(80,-265,70,40),(90,-180,55,30),(160,-165,60,34),(220,-125,50,30),(265,-75,32,28)]),
 "azalea": ("bark", [([(-20,0),(150,-90),(-30,-130),(100,-240)],70,36), ([(100,-240),(180,-330),(40,-290),(20,-370)],36,6),
                     ([(25,-105),(-70,-140),(-60,-90),(-210,-150)],30,4), ([(70,-300),(110,-330),(140,-310),(200,-320)],12,3)],
            [(20,-390,105,45),(-75,-335,75,32),(140,-335,80,30),(-200,-160,70,32),(-120,-185,90,40),(-60,-150,55,24)]),
 "pine": ("grey", [([(-80,0),(-100,-130),(0,-160),(10,-250)],52,24), ([(10,-250),(140,-260),(0,-320),(40,-390)],22,5),
                   ([(-60,-30),(0,-200),(80,-130),(210,-200)],36,4), ([(-60,-15),(30,-90),(90,-70),(210,-90)],24,4), ([(0,-200),(-40,-260),(-80,-250),(-130,-290)],16,3)],
          [(40,-395,80,30),(110,-350,60,24),(-130,-300,75,34),(-50,-210,55,28),(110,-230,85,32),(220,-205,65,28),(170,-165,60,24),(130,-85,75,28),(230,-105,55,26)]),
 "elm": ("grey", [([(20,-55),(40,-150),(-180,-150),(-110,-230)],46,27), ([(-110,-230),(-50,-310),(100,-220),(20,-370)],27,5),
                  ([(-15,-125),(-40,-230),(70,-150),(170,-205)],20,3), ([(-100,-240),(-150,-260),(-160,-280),(-200,-280)],13,3), ([(25,-285),(80,-300),(100,-310),(130,-300)],10,3)],
         [(20,-390,95,40),(-70,-345,75,32),(-200,-285,70,28),(80,-330,55,30),(140,-290,75,30),(200,-215,65,32),(100,-200,45,22)])}

def container(kind, r):
    """Pot (or driftwood) and ground details, each matching its reference photo."""
    def moss(n, w, top, deep):
        return "".join(f'<circle cx="{r.uniform(-w,w):.0f}" cy="{r.uniform(top,deep):.0f}" r="{r.uniform(3,9):.0f}" fill="{r.choice(["#3F5E18","#5F8222","#87A834"])}"/>' for _ in range(n))
    if kind == "sakura":
        grain = "".join(f'<path d="M{-285+k*6} {-62+k*12}Q{-190+k*8} {-20+k*6} {-40-k*9} {20+k*5}" fill="none" stroke="#3A332C" stroke-width="2.5" opacity=".6"/>' for k in range(9))
        return f'<path d="M-290-75L-215-88Q-170-40-110-48Q-60 10 10 45L-5 75L-200 66Q-240 20-255-20Z" fill="url(#stone)"/>{grain}'
    if kind == "elm":
        rocks = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="url(#stone)"/>' for x, y, a, b in [(-135,-22,48,30),(-185,0,28,22),(-75,0,36,18),(100,-5,55,32),(180,-2,24,20)])
        return ('<path d="M-225 5H225Q200 72 100 80H-100Q-200 72-225 5Z" fill="url(#clay)"/><rect x="-230" y="-2" width="460" height="14" rx="7" fill="#C4764E"/>'
                + moss(220, 110, -45, 0) + rocks)
    if kind == "juniper":
        return ('<path d="M-215 0H215Q205 58 120 66H-120Q-205 58-215 0Z" fill="url(#cream)"/><rect x="-220" y="-7" width="440" height="13" rx="6" fill="#8A4B36"/>'
                + "".join(f'<circle cx="{r.uniform(-200,200):.0f}" cy="{r.uniform(-13,-4):.0f}" r="{r.uniform(2,5):.0f}" fill="{r.choice(["#8F8776","#6E6757","#B0A894"])}"/>' for _ in range(110)))
    if kind == "azalea":
        return ('<path d="M-175 0H175L150 68H-150Z" fill="url(#clay)"/><rect x="-188" y="-8" width="376" height="17" rx="6" fill="#7B4A38"/>'
                '<rect x="-240" y="80" width="480" height="18" rx="5" fill="#35180F"/><rect x="-130" y="66" width="50" height="15" fill="#5C2C19"/><rect x="80" y="66" width="50" height="15" fill="#5C2C19"/>' + moss(150, 130, -20, -4))
    shrub = "".join(f'<use href="#elm{r.randint(2,3)}" transform="translate({-130+math.cos(a)*d*75:.0f} {-48+math.sin(a)*d*48:.0f}) rotate({r.randint(0,359)})" style="filter:hue-rotate(-25deg) brightness(1.3)"/>'
                    for a, d in [(r.uniform(0, 6.28), math.sqrt(r.random())) for _ in range(260)])
    return '<path d="M-240-2H240Q200 44 110 46H-110Q-200 44-240-2Z" fill="url(#pot)"/><rect x="-242" y="-8" width="484" height="11" rx="5" fill="#657283"/>' + moss(130, 210, -15, -5) + shrub

def tree(kind, grow, seed, density=1.0, petals=True):
    """A bonsai with its soil line at (0,0)."""
    r = random.Random(seed)
    bark, limbs, clouds = DESIGNS[kind]
    wood = "".join(limb(p, a, b, bark) for p, a, b in limbs)
    x0, y0 = limbs[0][0][0]
    for dx in (-90, -55, 45, 85):  # roots gripping the soil
        if kind != "sakura":
            wood += limb([(x0, y0-18), (x0+dx*.3, y0-20), (x0+dx*.7, y0), (x0+dx, -3 if kind != "elm" else -12)], 22, 3, bark)
    if kind in ("juniper", "azalea"):  # twisted grain
        p = limbs[0][0]
        for o in (-22, -9, 7, 21):
            wood += (f'<path d="M{p[0][0]+o} {p[0][1]}C{p[1][0]+o*1.4} {p[1][1]} {p[2][0]-o} {p[2][1]} {p[3][0]+o*.4} {p[3][1]}" fill="none" '
                     f'stroke="{"#6B553F" if kind == "juniper" else "#2A180E"}" stroke-width="3" opacity=".75"/>')
    dens = density * {"sakura": .65, "azalea": .8, "juniper": 1.25}.get(kind, 1)
    crown = "".join(pad(kind, *c, grow, dens, r, i) for i, c in enumerate(clouds))
    ground = container(kind, r)
    fall = ""
    if petals and grow > .15:
        for k in range(16):
            px, py, rx, ry = r.choice(clouds)
            fall += (f'<g transform="translate({px + r.uniform(-rx, rx):.0f} {py:.0f})"><use class="f" href="#{kind}{r.choice((1,2,3))}" '
                     f'style="animation-delay:-{r.uniform(0,11):.1f}s;animation-duration:{r.uniform(8,13):.1f}s;--x:{r.uniform(-110,70):.0f}px;--y:{-py+r.uniform(-8,50):.0f}px"/></g>')
    shadow = '<ellipse cx="0" cy="92" rx="260" ry="12" fill="#000" opacity=".45"/>'
    sway = f'<g class="t">{wood}{crown}</g>'
    # the elm's roots sit on top of its moss mound; other trunks start inside their pot
    return shadow + (ground + sway if kind in ("elm", "sakura") else sway + ground) + fall

CSS = ('<style>.w{animation:w 5s ease-in-out infinite alternate}@keyframes w{from{transform:rotate(-1.3deg)}to{transform:rotate(1.5deg) translateX(2px)}}'
       '.t{animation:t 8s ease-in-out infinite alternate}@keyframes t{from{transform:rotate(-.45deg)}to{transform:rotate(.55deg)}}'
       '.f{opacity:0;animation:f linear infinite}@keyframes f{8%{opacity:1}25%{transform:translate(calc(var(--x)*.5),calc(var(--y)*.25)) rotate(110deg)}'
       '50%{transform:translate(calc(var(--x)*.2),calc(var(--y)*.5)) rotate(200deg)}75%{transform:translate(calc(var(--x)*.9),calc(var(--y)*.75)) rotate(300deg)}'
       '88%{opacity:1}100%{opacity:0;transform:translate(var(--x),var(--y)) rotate(420deg)}}'
       '@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>')

def fetch(year):
    url = f"https://github.com/users/{USER}/contributions?from={year}-01-01&to={year}-12-31"
    html = urllib.request.urlopen(urllib.request.Request(url, headers={"X-Requested-With": "XMLHttpRequest", "User-Agent": "profile-readme"}), timeout=30).read().decode()
    counts = {}
    for cid, text in re.findall(r'<tool-tip[^>]*for="(contribution-day-component-\d+-\d+)"[^>]*>\s*([^<]+)', html):
        m = re.match(r"([\d,]+) contribution", text)
        counts[cid] = int(m[1].replace(",", "")) if m else 0
    days = {}
    for tag in re.findall(r'<td[^>]*data-date="[^>]*>', html):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        if a["data-date"].startswith(str(year)):
            days[a["data-date"]] = counts.get(a.get("id"), 0)
    if not days:
        raise SystemExit("GitHub page layout changed: no days found, keeping the old image")
    return days

def text(x, y, s, size, fill="#fff", anchor="start", weight=400):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>'

def garden(year, days, path):
    total = sum(days.values())
    prog = [min(1, max(0, (total - a) / (b - a))) for _, a, b, _ in TREES]
    cur = next((i for i, p in enumerate(prog) if p < 1), len(TREES) - 1)
    name, start, end, kind = TREES[cur]
    status = f"{end - total} more to complete {name}" if total < end else "All five trees collected"
    body = (text(44, 68, f"{year} Bonsai Garden", 42, weight=800) + text(44, 100, status, 19, MUTED)
            + text(1156, 72, total, 54, ORANGE, "end", 900) + text(1156, 100, "contributions", 18, MUTED, "end")
            + '<circle cx="600" cy="360" r="330" fill="url(#sun)"/>'
            + f'<g transform="translate(600 610)">{tree(kind, .3 + .7*prog[cur], year + cur)}</g>'
            + text(600, 735, f"{name}  {min(total, end) - start} / {end - start}", 24, anchor="middle", weight=700)
            + f'<rect x="420" y="750" width="360" height="8" rx="4" fill="{PANEL}"/><rect x="420" y="750" width="{360*prog[cur]:.0f}" height="8" rx="4" fill="{ORANGE}"/>')
    for i, (n, a, b, k) in enumerate(TREES):  # collection shelf
        x, done = 44 + i * 226, prog[i] >= 1
        open_ = done or i == cur
        art = tree(k, 1 if done else .3 + .7*prog[i], year + i, .35, False)
        body += (f'<rect x="{x}" y="786" width="208" height="224" rx="18" fill="{PANEL}" stroke="{ORANGE if i == cur else "#3A2416"}" stroke-width="2"/>'
                 f'<g transform="translate({x+104} 938) scale(.3)" opacity="{1 if open_ else .18}">{art}</g>'
                 + text(x+104, 980, n, 17, anchor="middle", weight=700)
                 + text(x+104, 1000, "Collected" if done else "Locked" if i != cur else f"{total - a} / {b - a}", 14, ORANGE if done else MUTED, "middle"))
    first = datetime.date(year, 1, 1)
    peak = max(days.values()) or 1
    for n in range((datetime.date(year, 12, 31) - first).days + 1):
        d = first + datetime.timedelta(n)
        w, wd = divmod(n + (first.weekday() + 1) % 7, 7)
        x, y = 44 + w * 21, 1050 + wd * 21
        c = days.get(d.isoformat(), 0)
        lv = min(4, 1 + int((c / peak) ** .5 * 3.99)) if c else 0
        body += f'<rect x="{x}" y="{y}" width="16" height="16" rx="3" fill="{[PANEL, "#5A2C0C", "#99470E", "#D96A12", "#FFA94D"][lv]}"/>'
        if d.day == 1:
            body += text(x, 1038, f"{d:%b}", 14, MUTED)
    open(path, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1220" viewBox="0 0 1200 1220" role="img" aria-label="{year} bonsai garden, {total} contributions" font-family="Segoe UI,Arial,sans-serif">'
                          f'<defs>{DEFS}</defs>{CSS}<rect width="1200" height="1220" rx="24" fill="{BG}"/>{body}</svg>')
    print(path, total)

if __name__ == "__main__":
    year = datetime.date.today().year
    if "--preview" in sys.argv:  # every tree unlocked, sample data
        garden(year, {f"{year}-{m:02}-{d:02}": 6 for m in range(1, 13) for d in range(1, 29)}, "preview.svg")
    else:
        garden(year, fetch(year), "assets/contrib.svg")
        last = f"assets/garden-{year-1}.svg"
        if datetime.date.today().month == 1:  # keep refreshing through January, then frozen forever
            garden(year - 1, fetch(year - 1), last)
