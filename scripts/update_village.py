"""Render the public-facing GitHub contribution calendar as a ninja village."""
import datetime as dt
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

LOGIN = "khoadepzaj"
query = """query($login:String!, $from:DateTime!, $to:DateTime!) {
  user(login:$login) {
    contributionsCollection(from:$from,to:$to) {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
  }
}"""
now = dt.datetime.now(dt.timezone.utc)
variables = {"login": LOGIN, "from": (now - dt.timedelta(days=364)).isoformat(), "to": now.isoformat()}
req = Request("https://api.github.com/graphql", data=json.dumps({"query": query, "variables": variables}).encode(), headers={
    "Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
    "Content-Type": "application/json",
    "User-Agent": "AndroidPlus-Shinobi-Profile",
})
with urlopen(req, timeout=30) as response:
    result = json.load(response)
if result.get("errors"):
    raise RuntimeError("GitHub GraphQL returned an error: " + str(result["errors"]))
cal = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = cal["weeks"]
days = [d for w in weeks for d in w["contributionDays"]]
total = cal["totalContributions"]
active = sum(d["contributionCount"] > 0 for d in days)
streak = 0
for d in reversed(days):
    if d["contributionCount"] > 0:
        streak += 1
    elif d["date"] != now.date().isoformat():
        break
rank = "HỌC VIÊN" if total < 25 else "GENIN" if total < 150 else "CHUNIN" if total < 500 else "JONIN" if total < 1000 else "KAGE"
out = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="382" viewBox="0 0 960 382" role="img" aria-labelledby="title">
<title id="title">Lịch đóng góp GitHub: {total} đóng góp, {active} ngày hoạt động</title>
<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#10162d"/><stop offset="1" stop-color="#383450"/></linearGradient><linearGradient id="wall" x2="0" y2="1"><stop stop-color="#49445b"/><stop offset="1" stop-color="#22293e"/></linearGradient></defs>
<rect width="960" height="382" rx="18" fill="url(#sky)"/>
<circle cx="861" cy="69" r="34" fill="#ffda93"/>
<path d="M0 174 100 105 200 165 312 81 420 169 530 113 620 162 760 94 960 170V382H0Z" fill="#33344c"/>
<g font-family="Arial,sans-serif">
<text x="28" y="38" font-size="13" letter-spacing="3" fill="#f4ae73">忍  ·  GITHUB ACTIVITY</text>
<text x="28" y="77" font-size="29" font-weight="bold" fill="#fff1d7">LÀNG NINJA VỀ ĐÊM</text>
<text x="28" y="112" font-size="16" fill="#fbb778">{total} đóng góp</text>
<text x="220" y="112" font-size="16" fill="#fbb778">{active} ngày hoạt động</text>
<text x="431" y="112" font-size="16" fill="#fbb778">{streak} ngày liên tiếp</text>
<text x="28" y="141" font-size="13" fill="#c3bdd1">Cấp bậc vui: {rank} · 365 ngày gần nhất</text>
</g>''']
x0 = 29
step = 16.7
for start in range(0, len(weeks), 4):
    n = min(4, len(weeks) - start)
    x = x0 + start * step
    width = n * step - 2
    out.append(f'<rect x="{x-2:.1f}" y="192" width="{width:.1f}" height="143" rx="3" fill="url(#wall)"/><path d="M{x-6:.1f} 195l{width/2+4:.1f} -26 {width/2+4:.1f} 26Z" fill="#151d30" stroke="#a46854" stroke-width="1"/>')
colors = ["#292d3d", "#976447", "#d48d4f", "#ffb757", "#ffe3a1"]
for i, week in enumerate(weeks):
    for day in week["contributionDays"]:
        count = day["contributionCount"]
        level = 0 if count == 0 else 1 if count <= 2 else 2 if count <= 5 else 3 if count <= 9 else 4
        x = x0 + i * step + 1
        y = 202 + day["weekday"] * 18
        out.append(f'<g><title>{day["date"]}: {count} đóng góp</title><rect x="{x:.1f}" y="{y}" width="12" height="13" rx="2" fill="{colors[level]}"/><path d="M{x+6:.1f} {y}v13" stroke="#161a28" opacity=".44"/></g>')
out.append('<path d="M0 335H960V382H0Z" fill="#141b2d"/>')
out.append(f'<text x="28" y="365" font-family="Arial,sans-serif" font-size="12" fill="#c2bdcb">Cập nhật: {now.date().isoformat()} UTC · GitHub contributions</text>')
for i, color in enumerate(colors):
    out.append(f'<rect x="{810+i*22}" y="350" width="15" height="15" rx="2" fill="{color}"/>')
out.append('</svg>')
Path("assets").mkdir(exist_ok=True)
Path("assets/village.svg").write_text("".join(out), encoding="utf-8")
