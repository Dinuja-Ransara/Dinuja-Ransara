"""Draws the project cards, using the logos published on dinujaransara.dev."""
import base64, urllib.request

P = [("Eventra", "Eventra", "Event platform", "with a live demo", "#d9b98c"),
     ("GitLore", "GitLore", "Git history as", "game-like campaign maps", "#9dbf9e"),
     ("Recruitment Platform", "Recruitment-Platform", "AI recruiting with", "explainable CV matching", "#d3a4a4"),
     ("Locus", "Locus", "TypeScript", "project", "#9bb4cc"),
     ("Sentinel File System", "Sentinel-File-System", "TypeScript", "project", "#b7a9cc")]

for n, (name, file, l1, l2, c) in enumerate(P):
    try:
        res = urllib.request.urlopen(urllib.request.Request(f"https://www.dinujaransara.dev/{file}.png", headers={"User-Agent": "profile-readme"}), timeout=30)
        data = res.read()
        if not data.startswith(b"\x89PNG"):
            raise ValueError("not a PNG")
        logo = f'<image x="36" y="36" width="96" height="96" href="data:image/png;base64,{base64.b64encode(data).decode()}"/>'
    except Exception as err:
        print(name, "logo not loaded:", err)
        logo = f'<text x="84" y="103" text-anchor="middle" font-size="52" font-weight="800" fill="{c}">{name[0]}</text>'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="580" height="300" viewBox="0 0 580 300" role="img" aria-label="{name}" font-family="Segoe UI,Arial,sans-serif">'
           '<style>.s{animation:s 7s ease-in-out infinite}@keyframes s{0%,35%{transform:translateX(-300px)}75%,100%{transform:translateX(800px)}}@media (prefers-reduced-motion:reduce){*{animation:none!important}.s{display:none}}</style>'
           f'<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1b2028"/><stop offset="1" stop-color="#0f1217"/></linearGradient>'
           f'<radialGradient id="h"><stop offset="0" stop-color="{c}" stop-opacity=".22"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
           '<linearGradient id="w"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
           '<clipPath id="k"><rect width="580" height="300" rx="28"/></clipPath></defs>'
           f'<g clip-path="url(#k)"><rect width="580" height="300" fill="url(#b)"/><circle cx="520" cy="30" r="220" fill="url(#h)"/><g class="s"><path d="M80 0H220L120 300H-20Z" fill="url(#w)"/></g></g>'
           f'<rect x="1" y="1" width="578" height="298" rx="27" fill="none" stroke="{c}" stroke-opacity=".35" stroke-width="2"/>'
           f'<rect x="32" y="32" width="104" height="104" rx="24" fill="#0b0d11" stroke="#2b313b"/>{logo}'
           f'<text x="36" y="188" font-size="38" font-weight="700" fill="#eceae3">{name}</text>'
           f'<text x="36" y="228" font-size="24" fill="#9aa3ad">{l1}</text><text x="36" y="260" font-size="24" fill="#9aa3ad">{l2}</text>'
           f'<circle cx="530" cy="250" r="24" fill="{c}"/><path d="M522 258l16-16m-12 0h12v12" stroke="#12151a" stroke-width="3" fill="none"/></svg>')
    open(f"assets/project-{n}.svg", "w").write(svg)
