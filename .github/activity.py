import json, subprocess
from pathlib import Path
from datetime import datetime, timedelta, timezone

today = datetime.now(timezone(timedelta(hours=5, minutes=30))).date()
start = today - timedelta(days=364)
query = """query($a:DateTime!, $b:DateTime!) {
  user(login:"CypherNinjaa") {
    contributionsCollection(from:$a,to:$b) {
      totalCommitContributions totalPullRequestContributions totalIssueContributions
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}"""
data = json.loads(subprocess.check_output([
    "gh","api","graphql","-f","query="+query,"-f",f"a={start}T00:00:00Z",
    "-f",f"b={today}T23:59:59Z"
]))["data"]["user"]["contributionsCollection"]
days = {d["date"]:d["contributionCount"] for w in data["contributionCalendar"]["weeks"] for d in w["contributionDays"]}
counts = [days[str(start+timedelta(days=i))] for i in range(365)]
best = current = 0
for n in counts if counts[-1] else counts[:-1]:
    current = current+1 if n else 0
    best = max(best,current)
print(today,sum(counts),current,best)
svg = """<svg xmlns="http://www.w3.org/2000/svg" width="1050" height="218" viewBox="0 0 1050 218" font-family="Arial,sans-serif">
<rect width="1050" height="218" rx="12" fill="#0d1117"/>
<path d="M22 48V32M33 48V20M44 48V26 M618 18V200" stroke="#bd72fa" stroke-width="5"/>
<text x="65" y="46" fill="white" font-size="32" font-weight="bold">GitHub Stats</text>
<text x="651" y="46" fill="white" font-size="32" font-weight="bold">Coding Streak</text>"""
for x,label,value in [(93,"Contributions",sum(counts)),(249,"Commits",data["totalCommitContributions"]),(394,"Pull requests",data["totalPullRequestContributions"]),(542,"Issues",data["totalIssueContributions"]),(730,"Current days",current),(935,"Best days",best)]:
    color = "#26e4fa" if x in (93,730) else "#cf91ff"
    svg += f'<g text-anchor="middle"><text x="{x}" y="117" font-size="44" font-weight="bold" fill="{color}">{value:,}</text><text x="{x}" y="150" font-size="20" fill="#dbdbee">{label}</text></g>'
svg += f'<text x="25" y="198" fill="#abb0ca" font-size="17">Last 365 days · {start} — {today}</text><text x="650" y="198" fill="#abb0ca" font-size="17">Consecutive GitHub contribution days</text></svg>'
Path("dist").mkdir(exist_ok=True)
Path("dist/stats.svg").write_text(svg,encoding="utf8")
