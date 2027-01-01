"""Generate GitHub stats and top-language SVG cards into ./stats."""
import json, os, urllib.request
from html import escape

USER = os.environ["GH_USER"]
TOKEN = os.environ["GH_TOKEN"]
BG, TITLE, TEXT, ACCENT = "#0d1117", "#58a6ff", "#8b949e", "#58a6ff"

def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={
        "Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)

repos, page = [], 1
while True:
    batch = api(f"/users/{USER}/repos?per_page=100&page={page}&type=owner")
    repos += batch
    if len(batch) < 100: break
    page += 1
own = [r for r in repos if not r["fork"]]

stars = sum(r["stargazers_count"] for r in own)
commits = api(f"/search/commits?q=author:{USER}&per_page=1")["total_count"]
prs = api(f"/search/issues?q=author:{USER}+type:pr&per_page=1")["total_count"]
issues = api(f"/search/issues?q=author:{USER}+type:issue&per_page=1")["total_count"]

langs = {}
for r in own:
    for k, v in api(f"/repos/{USER}/{r['name']}/languages").items():
        langs[k] = langs.get(k, 0) + v

FONT = "font-family:'Segoe UI',Ubuntu,sans-serif"

def card(h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="420" height="{h}" viewBox="0 0 420 {h}">'
            f'<rect width="420" height="{h}" rx="6" fill="{BG}"/>'
            f'<text x="25" y="35" fill="{TITLE}" style="{FONT};font-size:18px;font-weight:600">{escape(title)}</text>'
            f'{body}</svg>')

rows = [("Total stars", stars), ("Commits (public)", commits), ("Pull requests", prs),
        ("Issues", issues), ("Public repos", len(own))]
body = "".join(
    f'<circle cx="31" cy="{66+i*28}" r="4" fill="{ACCENT}"/>'
    f'<text x="45" y="{71+i*28}" fill="{TEXT}" style="{FONT};font-size:14px">{n}:</text>'
    f'<text x="300" y="{71+i*28}" fill="{TEXT}" style="{FONT};font-size:14px;font-weight:700">{v:,}</text>'
    for i, (n, v) in enumerate(rows))
os.makedirs("stats", exist_ok=True)
open("stats/github-stats.svg", "w").write(card(60 + len(rows)*28, f"{USER}'s GitHub Stats", body))

COLORS = ["#58a6ff", "#f78166", "#3fb950", "#d2a8ff", "#e3b341", "#ff7b72", "#79c0ff", "#56d364"]
top = sorted(langs.items(), key=lambda x: -x[1])[:8]
total = sum(v for _, v in top) or 1
bar, x = "", 25
for i, (_, v) in enumerate(top):
    w = 370 * v / total
    bar += f'<rect x="{x:.1f}" y="52" width="{w:.1f}" height="8" fill="{COLORS[i]}"/>'
    x += w
labels = "".join(
    f'<circle cx="{31+(i%2)*190}" cy="{84+(i//2)*24}" r="5" fill="{COLORS[i]}"/>'
    f'<text x="{43+(i%2)*190}" y="{89+(i//2)*24}" fill="{TEXT}" style="{FONT};font-size:13px">'
    f'{escape(n)} {100*v/total:.1f}%</text>'
    for i, (n, v) in enumerate(top))
open("stats/top-langs.svg", "w").write(card(80 + ((len(top)+1)//2)*24, "Most Used Languages", bar + labels))
