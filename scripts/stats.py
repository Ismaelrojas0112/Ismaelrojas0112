"""Genera stats.svg con datos publicos de GitHub. Solo usa la libreria estandar."""
import json
import os
import sys
import urllib.request
from html import escape

LOGIN = os.environ.get("GITHUB_REPOSITORY_OWNER", "Ismaelrojas0112")
QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
                 "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get("errors") or not body.get("data", {}).get("user"):
        sys.exit("GitHub no devolvio datos: %s" % body.get("errors"))
    return body["data"]["user"]


def plural(n, uno, varios):
    return "%d %s" % (n, uno if n == 1 else varios)


def render(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
    activos = sum(1 for d in days if d)
    racha = mejor = 0
    for d in days:
        racha = racha + 1 if d else 0
        mejor = max(mejor, racha)

    langs = {}
    for repo in user["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            size, _ = langs.get(e["node"]["name"], (0, ""))
            langs[e["node"]["name"]] = (size + e["size"], e["node"]["color"] or "#8b949e")
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:5]
    total = sum(v[0] for _, v in top) or 1

    filas = [
        ("Nombre", "Ismael Rojas Carlos"),
        ("Rol", "Cloud & Automation Engineer"),
        ("Contribuciones", "%d en el último año" % cal["totalContributions"]),
        ("Días activos", plural(activos, "día", "días")),
        ("Mejor racha", plural(mejor, "día seguido", "días seguidos")),
        ("Repos públicos", str(user["repositories"]["totalCount"])),
    ]
    texto = "".join(
        '<text x="300" y="%d" class="k">%s</text><text x="450" y="%d" class="v">%s</text>'
        % (126 + i * 25, escape(k), 126 + i * 25, escape(v)) for i, (k, v) in enumerate(filas))

    barra, leyenda, x = "", "", 300.0
    for i, (name, (size, color)) in enumerate(top):
        w = 520 * size / total
        barra += '<rect x="%.1f" y="278" width="%.1f" height="10" fill="%s"/>' % (x, w, color)
        x += w
        lx, ly = 300 + (i % 3) * 176, 313 + (i // 3) * 23
        leyenda += ('<circle cx="%d" cy="%d" r="5" fill="%s"/><text x="%d" y="%d" class="s">%s %.0f%%</text>'
                    % (lx + 5, ly - 4, color, lx + 17, ly, escape(name), 100 * size / total))

    return '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 360" role="img" aria-label="Estadísticas de GitHub de Ismael Rojas Carlos">
<style>
text{font-family:ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace;font-size:15px}
.k{fill:#58a6ff;font-weight:600}.v{fill:#e6edf3}.s{fill:#c9d1d9;font-size:13px}.t{fill:#8b949e;font-size:13px}.p{fill:#3fb950;font-weight:600}
.n{animation:n 2.4s infinite}.n1{animation-delay:.3s}.n2{animation-delay:.6s}
@keyframes n{0%%,100%%{opacity:.55}40%%{opacity:1}}
@media (prefers-reduced-motion:reduce){.n{animation:none}}
</style>
<clipPath id="c"><rect x="300" y="278" width="520" height="10" rx="5"/></clipPath>
<rect x=".5" y=".5" width="859" height="359" rx="10" fill="#0d1117" stroke="#30363d"/>
<path d="M1 36V10a9 9 0 0 1 9-9h840a9 9 0 0 1 9 9v26z" fill="#161b22"/><path d="M1 36.500h858" stroke="#30363d"/>
<circle cx="22" cy="19" r="6" fill="#ff5f56"/><circle cx="42" cy="19" r="6" fill="#ffbd2e"/><circle cx="62" cy="19" r="6" fill="#27c93f"/>
<text x="430" y="23" text-anchor="middle" class="t">ismael@github: ~</text>
<text x="40" y="72"><tspan class="p">ismael@github</tspan><tspan class="v">:~$ git stats --global</tspan></text>
<g transform="translate(152 218)"><path d="M-62 50a38 38 0 0 1-6-75a52 52 0 0 1 98-22a42 42 0 0 1 48 41a30 30 0 0 1-8 56z" transform="scale(1.2)" fill="#161b22" stroke="#58a6ff" stroke-width="2.50" stroke-linejoin="round"/>
<g transform="translate(4 -2)"><path d="M-52 -20L0 -38M-52 -20L0 0M-52 -20L0 38M-52 20L0 -38M-52 20L0 0M-52 20L0 38M0 -38L52 -20M0 -38L52 20M0 0L52 -20M0 0L52 20M0 38L52 -20M0 38L52 20" stroke="#484f58" stroke-width="1.5" fill="none"/>
<circle class="n n0" cx="-52" cy="-20" r="8" fill="#3fb950"/><circle class="n n0" cx="-52" cy="20" r="8" fill="#3fb950"/><circle class="n n1" cx="0" cy="-38" r="8" fill="#58a6ff"/><circle class="n n1" cx="0" cy="0" r="8" fill="#58a6ff"/><circle class="n n1" cx="0" cy="38" r="8" fill="#58a6ff"/><circle class="n n2" cx="52" cy="-20" r="8" fill="#bc8cff"/><circle class="n n2" cx="52" cy="20" r="8" fill="#bc8cff"/></g></g>
<path d="M300 100h520" stroke="#30363d"/>
%s<g clip-path="url(#c)">%s</g>%s
</svg>
''' % (texto, barra, leyenda)


if __name__ == "__main__":
    svg = render(fetch())
    with open("stats.svg", "w", encoding="utf-8") as f:
        f.write(svg)
