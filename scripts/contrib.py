"""Draws assets/contrib.svg: your contribution grid lit by a sweeping light beam."""
import json, os, urllib.request

def fetch():
    token = os.environ.get("GH_TOKEN")
    if not token:
        return None
    q = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{weekday contributionLevel}}}}}}"
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"u": "Dinuja-Ransara"}}).encode(),
        {"Authorization": "bearer " + token})
    data = json.load(urllib.request.urlopen(req))
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]

cal = fetch()
weeks = cal["weeks"] if cal else [{"contributionDays": [{"weekday": d, "contributionLevel": "NONE"} for d in range(7)]}] * 53
colors = {"NONE": "#181a17", "FIRST_QUARTILE": "#24420f", "SECOND_QUARTILE": "#3f7214", "THIRD_QUARTILE": "#71BF19", "FOURTH_QUARTILE": "#c3f53c"}
cells = ""
for x, week in enumerate(weeks):
    for day in week["contributionDays"]:
        level = day["contributionLevel"]
        px, py = 41 + x * 21, 62 + day["weekday"] * 21
        live = "" if level == "NONE" else f' class="k" style="animation-delay:{x / len(weeks) * 6:.2f}s"'
        cells += f'<rect x="{px}" y="{py}" width="16" height="16" rx="8" fill="{colors[level]}"{live}/>'
total = f'{cal["totalContributions"]} contributions in the last year' if cal else "Waiting for the first workflow run"
css = (".k{transform-box:fill-box;transform-origin:center;animation:k 6s infinite}"
       "@keyframes k{0%{transform:scale(1.5);filter:brightness(1.8)}12%,100%{transform:scale(1)}}"
       ".b{animation:b 6s linear infinite}@keyframes b{to{transform:translateX(1110px)}}"
       "@media (prefers-reduced-motion:reduce){*{animation:none!important}.b{opacity:0}}")
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="240" viewBox="0 0 1200 240" role="img" aria-label="Contribution grid">'
       f'<style>{css}</style><defs><linearGradient id="g"><stop offset="0" stop-color="#71BF19" stop-opacity="0"/><stop offset="1" stop-color="#71BF19" stop-opacity=".35"/></linearGradient>'
       f'<clipPath id="c"><rect width="1200" height="240" rx="20"/></clipPath></defs><g clip-path="url(#c)"><rect width="1200" height="240" fill="#0D0D0D"/>{cells}'
       f'<g class="b"><rect x="-49" y="52" width="90" height="164" fill="url(#g)"/><rect x="40" y="52" width="2" height="164" fill="#c3f53c"/></g></g>'
       f'<text x="600" y="36" text-anchor="middle" font-family="Arial,sans-serif" font-size="18" fill="#fff">{total}</text></svg>')
os.makedirs("assets", exist_ok=True)
open("assets/contrib.svg", "w").write(svg)
