import os
import urllib.request
import json
import html

USER = os.environ.get("GH_USER", "youngstartuper")
TOKEN = os.environ.get("GH_TOKEN", "")

url = f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner"
req = urllib.request.Request(url, headers={"User-Agent": "profile-updater"})
if TOKEN:
    req.add_header("Authorization", f"Bearer {TOKEN}")

with urllib.request.urlopen(req, timeout=20) as resp:
    repos = json.loads(resp.read().decode())

repos = [
    r for r in repos
    if not r.get("fork") and r.get("name") != USER and not r.get("private")
]
repos.sort(
    key=lambda r: (
        r.get("stargazers_count", 0),
        r.get("forks_count", 0),
        r.get("pushed_at", ""),
    ),
    reverse=True,
)
top = repos[:4]

rows_svg = []
y = 92
for i, r in enumerate(top, start=1):
    name = html.escape(r["name"])
    desc = html.escape((r.get("description") or "No description yet")[:78])
    lang = html.escape(r.get("language") or "Code")
    stars = r.get("stargazers_count", 0)
    rows_svg.append(f"""
    <g transform="translate(36, {y})">
      <rect width="1128" height="62" rx="12" fill="#0f172a" stroke="#334155" stroke-opacity="0.65"/>
      <text x="22" y="27" fill="#f8fafc" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="18" font-weight="700">#{i} {name}</text>
      <text x="22" y="49" fill="#94a3b8" font-family="system-ui, -apple-system, sans-serif" font-size="14">{desc}</text>
      <text x="975" y="37" fill="#818cf8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="14" text-anchor="end">{lang}</text>
      <text x="1104" y="37" fill="#34d399" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="15" font-weight="700" text-anchor="end">★ {stars}</text>
    </g>
    """)
    y += 74

height = 104 + len(top) * 74
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}">
  <defs>
    <linearGradient id="panel" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b1224"/>
      <stop offset="55%" stop-color="#111827"/>
      <stop offset="100%" stop-color="#1e1b4b"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="{height}" rx="18" fill="url(#panel)" stroke="#4f46e5" stroke-opacity="0.35"/>
  <text x="36" y="54" fill="#e2e8f0" font-family="system-ui, -apple-system, sans-serif" font-size="24" font-weight="700">Featured Projects · Auto-sorted by Stars</text>
  <text x="1164" y="54" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13" text-anchor="end">github.com/{html.escape(USER)}</text>
  {''.join(rows_svg)}
</svg>
"""

os.makedirs("assets", exist_ok=True)
with open("assets/featured.svg", "w", encoding="utf-8") as f:
    f.write(svg)