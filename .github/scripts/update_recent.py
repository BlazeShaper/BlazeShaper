"""README içindeki RECENT bölümünü en son güncellenen repolarla yeniler."""
import json
import os
import re
import urllib.request
from datetime import datetime, timezone

USER = os.environ.get("USERNAME", "BlazeShaper")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
EXCLUDE = {USER.lower(), "test"}
LIMIT = 5

req = urllib.request.Request(
    f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed",
    headers={"Accept": "application/vnd.github+json",
             **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})},
)
repos = json.load(urllib.request.urlopen(req))
repos = [r for r in repos if not r["fork"] and not r["archived"]
         and r["name"].lower() not in EXCLUDE]
repos.sort(key=lambda r: r["pushed_at"], reverse=True)


def ago(iso):
    days = (datetime.now(timezone.utc) - datetime.fromisoformat(iso.replace("Z", "+00:00"))).days
    if days == 0:
        return "today"
    if days == 1:
        return "yesterday"
    if days < 30:
        return f"{days} days ago"
    if days < 365:
        return f"{days // 30} months ago"
    return f"{days // 365} years ago"


rows = ["| Project | Language | Last update |", "|---|---|---|"]
for r in repos[:LIMIT]:
    desc = r["description"] or ""
    if len(desc) > 80:
        desc = desc[:77].rstrip() + "..."
    desc = desc.replace("|", "\\|").replace("<", "&lt;")
    name = f"[**{r['name']}**]({r['html_url']})"
    if desc:
        name += f"<br><sub>{desc}</sub>"
    rows.append(f"| {name} | `{r['language'] or '-'}` | {ago(r['pushed_at'])} |")

block = "\n".join(rows)
readme = open("README.md", encoding="utf-8").read()
new = re.sub(r"(<!--RECENT:START-->).*?(<!--RECENT:END-->)",
             lambda m: f"{m.group(1)}\n{block}\n{m.group(2)}", readme, flags=re.S)
if new != readme:
    open("README.md", "w", encoding="utf-8").write(new)
    print("README updated")
else:
    print("No change")
