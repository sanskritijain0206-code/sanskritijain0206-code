"""Builds pastel-pink GitHub stats and top-languages cards as SVGs."""
import json, os, urllib.request
from html import escape

USER = os.environ["USERNAME"]
TOKEN = os.environ["GITHUB_TOKEN"]
OUT = "profile-stats"

BG, TITLE, TEXT, MUTED, ACCENT = "#14111c", "#f8c8dc", "#e6dce2", "#9a8f96", "#f4a7c0"
BARS = ["#f8c8dc", "#f4a7c0", "#d68aa8", "#b9789a", "#8f5f78", "#cdb8c3"]

def gql(query, variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
    )
    data = json.load(urllib.request.urlopen(req))
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]

d = gql("""
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar { totalContributions }
    }
    repositoriesContributedTo(contributionTypes: [COMMIT, PULL_REQUEST, ISSUE]) { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}""", {"login": USER})["user"]

c = d["contributionsCollection"]
repos = d["repositories"]["nodes"]
stats = [
    ("Contributions (last year)", c["contributionCalendar"]["totalContributions"]),
    ("Commits", c["totalCommitContributions"] + c["restrictedContributionsCount"]),
    ("Pull Requests", c["totalPullRequestContributions"]),
    ("Issues", c["totalIssueContributions"]),
    ("Contributed to", d["repositoriesContributedTo"]["totalCount"]),
    ("Repositories", d["repositories"]["totalCount"]),
    ("Stars Earned", sum(r["stargazerCount"] for r in repos)),
]

langs = {}
for r in repos:
    for e in r["languages"]["edges"]:
        langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
total = sum(langs.values()) or 1
top = sorted(langs.items(), key=lambda x: -x[1])[:6]

FONT = "font-family='Segoe UI, Ubuntu, Helvetica, Arial, sans-serif'"
W, H = 420, 210

def card(title, body):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}' {FONT}>"
            f"<style>.f{{opacity:0;animation:in .6s ease forwards}}@keyframes in{{to{{opacity:1}}}}.g{{transform-origin:24px 0;transform:scaleX(0);animation:gr 1.4s .3s cubic-bezier(.2,.8,.2,1) forwards}}@keyframes gr{{to{{transform:scaleX(1)}}}}</style>"
            f"<rect width='{W}' height='{H}' rx='10' fill='{BG}' stroke='#f4a7c0' stroke-opacity='.25'/>"
            f"<text x='24' y='36' font-size='17' font-weight='600' fill='{TITLE}'>{escape(title)}</text>"
            f"{body}</svg>")

rows = ""
for i, (label, val) in enumerate(stats):
    y = 66 + i * 20
    rows += (f"<g class='f' style='animation-delay:{i*0.1:.1f}s'>"
             f"<circle cx='30' cy='{y-4}' r='3.5' fill='{ACCENT}'/>"
             f"<text x='44' y='{y}' font-size='13' fill='{TEXT}'>{escape(label)}:</text>"
             f"<text x='{W-28}' y='{y}' font-size='13' font-weight='600' fill='{TEXT}' text-anchor='end'>{val}</text></g>")

bar, x = "", 24
for i, (name, size) in enumerate(top):
    w = (W - 48) * size / total
    bar += f"<rect x='{x:.1f}' y='54' width='{w:.1f}' height='10' fill='{BARS[i]}'/>"
    x += w
bar = f"<clipPath id='c'><rect x='24' y='54' width='{W-48}' height='10' rx='5'/></clipPath><rect x='24' y='54' width='{W-48}' height='10' rx='5' fill='#231d2b'/><g clip-path='url(#c)'><g class='g'>{bar}</g></g>"
legend = ""
for i, (name, size) in enumerate(top):
    col, row = i % 2, i // 2
    lx, ly = 28 + col * 190, 94 + row * 28
    legend += (f"<g class='f' style='animation-delay:{i*0.1:.1f}s'>"
               f"<circle cx='{lx}' cy='{ly-4}' r='5' fill='{BARS[i]}'/>"
               f"<text x='{lx+12}' y='{ly}' font-size='13' fill='{TEXT}'>{escape(name)} "
               f"<tspan fill='{MUTED}'>{100*size/total:.1f}%</tspan></text></g>")
if not top:
    legend = f"<text x='24' y='100' font-size='13' fill='{MUTED}'>No language data yet</text>"

os.makedirs(OUT, exist_ok=True)
open(f"{OUT}/stats.svg", "w").write(card("Sanskriti's GitHub Stats", rows))
open(f"{OUT}/top-langs.svg", "w").write(card("Most Used Languages", bar + legend))
print(stats, top)
