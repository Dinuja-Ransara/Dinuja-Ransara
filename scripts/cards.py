"""Draws the project cards from the logos in assets/logos."""
import base64

P = [("Eventra", "Eventra", "Discover, create and", "manage events", "#d65bd0"),
     ("GitLore", "GitLore", "Repository visualization", "and workspace", "#6c7cf0"),
     ("Recruitment Platform", "Recruitment-Platform", "AI recruitment with", "explainable CV matching", "#2f8bff"),
     ("Locus", "Locus", "Spatial developer hub,", "zero context-switching", "#d4f716"),
     ("Sentinel File System", "Sentinel-File-System", "Secure, encrypted", "file sharing", "#4fae7a")]

for n, (name, file, l1, l2, c) in enumerate(P):
    logo = base64.b64encode(open(f"assets/logos/{file}.png", "rb").read()).decode()
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="580" height="160" viewBox="0 0 580 160" role="img" aria-label="{name}" font-family="Segoe UI,Arial,sans-serif">'
           '<style>.o{stroke-dasharray:16 84;animation:o 6s linear infinite}@keyframes o{to{stroke-dashoffset:-100}}@media (prefers-reduced-motion:reduce){.o{animation:none}}</style>'
           '<clipPath id="k"><rect x="18" y="18" width="124" height="124" rx="26"/></clipPath>'
           '<rect x="2" y="2" width="576" height="156" rx="30" fill="#12161d" stroke="#2a313c" stroke-width="2"/>'
           f'<rect class="o" x="2" y="2" width="576" height="156" rx="30" fill="none" stroke="{c}" stroke-width="3" pathLength="100"/>'
           f'<image x="18" y="18" width="124" height="124" clip-path="url(#k)" href="data:image/png;base64,{logo}"/>'
           f'<text x="164" y="58" font-size="32" font-weight="700" fill="#ffffff">{name}</text>'
           f'<text x="164" y="95" font-size="23" fill="#b4bdc8">{l1}</text><text x="164" y="125" font-size="23" fill="#b4bdc8">{l2}</text></svg>')
    open(f"assets/project-{n}.svg", "w").write(svg)
