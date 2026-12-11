import json, os, subprocess, sys, urllib.request
from datetime import date

USER = os.environ.get("GH_USER", "naivepage13")
TOKEN = os.environ.get("GITHUB_TOKEN") or subprocess.check_output(["gh", "auth", "token"], text=True).strip()
Q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{firstDay contributionDays{contributionCount date weekday}}}}}}"""
req = urllib.request.Request("https://api.github.com/graphql",
    data=json.dumps({"query": Q, "variables": {"u": USER}}).encode(),
    headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "profile-activity"})
cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks, total = cal["weeks"], cal["totalContributions"]
mx = max((d["contributionCount"] for w in weeks for d in w["contributionDays"]), default=0) or 1
cols = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
def lvl(n): return 0 if n == 0 else min(4, 1 + int(3 * (n - 1) / max(mx - 1, 1) + 0.0001))
S, G, L, T = 11, 3, 34, 24
W = L + len(weeks) * (S + G) + 10
H = T + 7 * (S + G) + 30
meses = ["jan","fev","mar","abr","mai","jun","jul","ago","set","out","nov","dez"]
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Atividade no GitHub">',
     f'<rect width="{W}" height="{H}" rx="8" fill="#0d1117"/>',
     f'<text x="{L}" y="16" font-family="Segoe UI,Arial,sans-serif" font-size="12" fill="#8b949e">{total} contribuições no último ano</text>']
last = -1
for i, w in enumerate(weeks):
    x = L + i * (S + G)
    m = int(w["firstDay"][5:7]) - 1
    if m != last and i < len(weeks) - 2:
        o.append(f'<text x="{x}" y="{T+4}" font-family="Segoe UI,Arial,sans-serif" font-size="10" fill="#8b949e" dy="-2">{meses[m]}</text>'); last = m
    for d in w["contributionDays"]:
        y = T + 8 + d["weekday"] * (S + G)
        o.append(f'<rect x="{x}" y="{y}" width="{S}" height="{S}" rx="2" fill="{cols[lvl(d["contributionCount"])]}"><title>{d["contributionCount"]} em {d["date"]}</title></rect>')
o.append("</svg>")
os.makedirs("assets", exist_ok=True)
open("assets/activity.svg", "w", encoding="utf-8").write("\n".join(o))
print("ok", total)
