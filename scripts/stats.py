"""Genera stats.svg con datos publicos de GitHub. Solo usa la libreria estandar."""
import json
import os
import sys
import urllib.request
from html import escape

LOGIN = os.environ.get("GITHUB_REPOSITORY_OWNER", "Ismaelrojas0112")
# El token del Action no ve los repos privados: actualiza este numero a mano.
PRIVATE_REPOS = 8
QUERY = """
query($login: String!) {
  user(login: $login) {
    publicRepos: repositories(ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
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
        ("Name", "Ismael Rojas Carlos"),
        ("Role", "Cloud & Automation Engineer · AI Builder"),
        ("Contributions", "%d in the last year" % cal["totalContributions"]),
        ("Active days", plural(activos, "day", "days")),
        ("Best streak", plural(mejor, "day in a row", "days in a row")),
        ("Public repos", str(user["publicRepos"]["totalCount"])),
        ("Private repos", str(PRIVATE_REPOS)),
    ]
    texto = "".join(
        '<text x="300" y="%d" class="k">%s</text><text x="450" y="%d" class="v">%s</text>'
        % (124 + i * 22, escape(k), 124 + i * 22, escape(v)) for i, (k, v) in enumerate(filas))

    barra, leyenda, x = "", "", 300.0
    for i, (name, (size, color)) in enumerate(top):
        w = 520 * size / total
        barra += '<rect x="%.1f" y="278" width="%.1f" height="10" fill="%s"/>' % (x, w, color)
        x += w
        lx, ly = 300 + (i % 3) * 176, 313 + (i // 3) * 23
        leyenda += ('<circle cx="%d" cy="%d" r="5" fill="%s"/><text x="%d" y="%d" class="s">%s %.0f%%</text>'
                    % (lx + 5, ly - 4, color, lx + 17, ly, escape(name), 100 * size / total))

    return '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 360" role="img" aria-label="GitHub stats for Ismael Rojas Carlos">
<style>
text{font-family:ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace;font-size:15px}
.k{fill:#58a6ff;font-weight:600}.v{fill:#e6edf3}.s{fill:#c9d1d9;font-size:13px}.t{fill:#8b949e;font-size:13px}.p{fill:#3fb950;font-weight:600}
.n{animation:n 2.4s infinite}.n1{animation-delay:.3s}.n2{animation-delay:.6s}.f{stroke-dasharray:6 5;animation:f 1s linear infinite}
@keyframes n{0%%,100%%{opacity:.65}40%%{opacity:1}}
@keyframes f{to{stroke-dashoffset:-11}}
@media (prefers-reduced-motion:reduce){.n,.f{animation:none}}
</style>
<clipPath id="c"><rect x="300" y="278" width="520" height="10" rx="5"/></clipPath>
<rect x=".5" y=".5" width="859" height="359" rx="10" fill="#0d1117" stroke="#30363d"/>
<path d="M1 36V10a9 9 0 0 1 9-9h840a9 9 0 0 1 9 9v26z" fill="#161b22"/><path d="M1 36.500h858" stroke="#30363d"/>
<circle cx="22" cy="19" r="6" fill="#ff5f56"/><circle cx="42" cy="19" r="6" fill="#ffbd2e"/><circle cx="62" cy="19" r="6" fill="#27c93f"/>
<text x="430" y="23" text-anchor="middle" class="t">ismael@github: ~</text>
<text x="40" y="72"><tspan class="p">ismael@github</tspan><tspan class="v">:~$ git stats --global</tspan></text>
<g transform="translate(152 0)">
<path d="M-58 104q-13 0-13 13v13q0 13-13 13q13 0 13 13v13q0 13 13 13M58 104q13 0 13 13v13q0 13 13 13q-13 0-13 13v13q0 13-13 13" fill="none" stroke="#3fb950" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M0 118V104" stroke="#bc8cff" stroke-width="3.5"/>
<circle class="n" cx="0" cy="100" r="5.500" fill="#bc8cff"/>
<rect x="-38" y="118" width="76" height="60" rx="17" fill="#161b22" stroke="#bc8cff" stroke-width="3.500"/>
<rect class="n n1" x="-20" y="136" width="10" height="15" rx="5" fill="#58a6ff"/>
<rect class="n n1" x="10" y="136" width="10" height="15" rx="5" fill="#58a6ff"/>
<path d="M-10 162q10 7 20 0" fill="none" stroke="#58a6ff" stroke-width="3" stroke-linecap="round"/>
<path class="f" d="M-14 206V182" stroke="#3fb950" stroke-width="2.5" fill="none"/>
<path class="f" d="M0 206V182" stroke="#3fb950" stroke-width="2.5" fill="none"/>
<path class="f" d="M14 206V182" stroke="#3fb950" stroke-width="2.5" fill="none"/>
<path d="M-62 50a38 38 0 0 1-6-75a52 52 0 0 1 98-22a42 42 0 0 1 48 41a30 30 0 0 1-8 56z" transform="translate(-4 290)scale(0.98)" fill="#161b22" stroke="#58a6ff" stroke-width="3.06" stroke-linejoin="round"/>
<g transform="translate(1 287)">
<path d="M-40 -15L0 -28M-40 -15L0 0M-40 -15L0 28M-40 15L0 -28M-40 15L0 0M-40 15L0 28M0 -28L40 -15M0 -28L40 15M0 0L40 -15M0 0L40 15M0 28L40 -15M0 28L40 15" stroke="#6e7681" stroke-width="1.5" fill="none"/>
<circle class="n n0" cx="-40" cy="-15" r="6.5" fill="#3fb950"/>
<circle class="n n0" cx="-40" cy="15" r="6.5" fill="#3fb950"/>
<circle class="n n1" cx="0" cy="-28" r="6.5" fill="#58a6ff"/>
<circle class="n n1" cx="0" cy="0" r="6.5" fill="#58a6ff"/>
<circle class="n n1" cx="0" cy="28" r="6.5" fill="#58a6ff"/>
<circle class="n n2" cx="40" cy="-15" r="6.5" fill="#bc8cff"/>
<circle class="n n2" cx="40" cy="15" r="6.5" fill="#bc8cff"/>
</g>
</g>
<path d="M300 100h520" stroke="#30363d"/>
%s<g clip-path="url(#c)">%s</g>%s
</svg>
''' % (texto, barra, leyenda)


if __name__ == "__main__":
    svg = render(fetch())
    with open("stats.svg", "w", encoding="utf-8") as f:
        f.write(svg)
