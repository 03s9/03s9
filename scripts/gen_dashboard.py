"""Gera dashboard.svg com dados do GitHub (stdlib only).

Números e salvos usam só dados públicos. LINGUAGENS soma também os repos privados
quando LANGS_TOKEN existe (PAT fine-grained, Metadata: read, todos os repos): só as
porcentagens agregadas saem no SVG, nunca nomes de repos privados.

Uso: GH_TOKEN=... [LANGS_TOKEN=...] python3 scripts/gen_dashboard.py <user> <saida.svg>
"""
import json, os, sys, urllib.request
from html import escape

from cardkit import card, frame

USER, OUT = sys.argv[1], sys.argv[2]
TOKEN = os.environ.get("GH_TOKEN", "")
LANGS_TOKEN = os.environ.get("LANGS_TOKEN", "")
MARKUP = {"HTML", "CSS", "Rich Text Format"}  # não é linguagem de programação
BLUE, CREAM, PINK = "#0032A8", "#FEF1CF", "#FC3B7F"


def api(path, token=TOKEN):
    req = urllib.request.Request("https://api.github.com" + path, headers={
        "Accept": "application/vnd.github+json", "User-Agent": "profile-dashboard",
        **({"Authorization": f"Bearer {token}"} if token else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def contributions():
    if not TOKEN:
        return None
    q = '{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions}}}}' % USER
    req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": q}).encode(),
                                 headers={"Authorization": f"Bearer {TOKEN}", "User-Agent": "profile-dashboard"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    except Exception:
        return None


user = api(f"/users/{USER}")
repos = [r for r in api(f"/users/{USER}/repos?per_page=100&type=owner") if not r["fork"] and not r["private"]]


def lang_repos():
    """(repos, token) para a soma de linguagens: públicos + privados com LANGS_TOKEN, senão só públicos."""
    if LANGS_TOKEN:
        try:
            own = [r for page in range(1, 4)
                   for r in api(f"/user/repos?affiliation=owner&per_page=100&page={page}", LANGS_TOKEN)]
            return [r for r in own if not r["fork"]], LANGS_TOKEN
        except Exception as e:
            print(f"::warning::LANGS_TOKEN falhou ({type(e).__name__}); linguagens só dos repos públicos")
    return repos, TOKEN


# Cada repo pesa 1, dividido pela fração de bytes de cada linguagem: um repo grande
# (ou com HTML gerado) não apaga os outros.
langs = {}
lrepos, ltoken = lang_repos()
for r in lrepos:
    by = {k: v for k, v in api(f"/repos/{r['owner']['login']}/{r['name']}/languages", ltoken).items() if k not in MARKUP}
    t = sum(by.values())
    for k, v in by.items():
        langs[k] = langs.get(k, 0) + v / t
total = sum(langs.values()) or 1
ranked = sorted(langs.items(), key=lambda kv: (-round(kv[1], 6), kv[0]))
top, rest = ranked[:5], [k for k, _ in ranked[5:]]
more = ("+ " + " · ".join(rest))[:52] if rest else ""
stars_recv = sum(r["stargazers_count"] for r in repos)
starred = [s for s in api(f"/users/{USER}/starred?per_page=30")
           if s["owner"]["login"].lower() != USER.lower() and not s["private"]][:5]
contrib = contributions()
nums = [("REPOS PÚBLICOS", len(repos)), ("ESTRELAS RECEBIDAS", stars_recv),
        ("SEGUIDORES", user["followers"]), ("CONTRIBUIÇÕES (12M)", "—" if contrib is None else contrib)]


b1 = ""
for i, (name, v) in enumerate(top):
    yy = 100 + i * 42; pct = v / total * 100; bw = max(4, round(pct / 100 * 250))
    b1 += (f'<text x="44" y="{yy+14}" class="t">{escape(name)}</text>'
           f'<rect x="170" y="{yy}" width="250" height="18" rx="4" fill="{BLUE}" fill-opacity=".15"/>'
           f'<rect class="gr" x="170" y="{yy}" width="{bw}" height="18" rx="4" fill="{PINK if i % 2 else BLUE}"/>'
           f'<text x="432" y="{yy+14}" class="t">{pct:.0f}%</text>')
if more:
    b1 += f'<text x="44" y="{100 + len(top) * 42 + 4}" class="t s">{escape(more)}</text>'
b2 = ""
for i, (lab, v) in enumerate(nums):
    cx, cy = 534 + (i % 2) * 220, 100 + (i // 2) * 90
    b2 += f'<text x="{cx}" y="{cy+34}" class="n">{escape(str(v))}</text><text x="{cx}" y="{cy+58}" class="t s">{lab}</text>'
b3 = ""
for i, s in enumerate(starred):
    yy = 438 + i * 30
    b3 += (f'<text x="44" y="{yy}" class="t">★ {escape(s["full_name"][:44])}</text>'
           f'<text x="600" y="{yy}" class="t">{escape(s["language"] or "—")}</text>'
           f'<text x="860" y="{yy}" class="t">{s["stargazers_count"]:,} ★</text>')
H = 438 + max(len(starred), 1) * 30 + 30
LABEL = "Dashboard: linguagens mais usadas, números do GitHub e repositórios salvos"
CSS = (f".h{{font:900 24px 'Courier New',ui-monospace,monospace;fill:{BLUE};letter-spacing:2px}}.t{{font:700 15px 'Courier New',ui-monospace,monospace;fill:{BLUE}}}"
       f".s{{font-size:13px}}.n{{font:900 40px 'Courier New',ui-monospace,monospace;fill:{BLUE}}}")
svg = frame(1000, H, LABEL, "Dashboard de status", CSS,
            card(20, 20, 470, 300, "LINGUAGENS", b1, 0) + card(510, 20, 470, 300, "NÚMEROS", b2, 1)
            + card(20, 340, 960, H - 372, "SALVOS", b3, 2))
open(OUT, "w", encoding="utf-8").write(svg)
print("ok", OUT, [k for k, _ in top], f"{len(lrepos)} repos nas linguagens", len(starred))

# ---- versão estreita (600px) para celular: fontes maiores em relação à largura ----
MW = 600
mb1 = ""
for i, (name, v) in enumerate(top):
    yy = 96 + i * 44; pct = v / total * 100; bw = max(4, round(pct / 100 * 300))
    mb1 += (f'<text x="44" y="{yy+15}" class="t">{escape(name)}</text>'
            f'<rect x="170" y="{yy}" width="300" height="20" rx="4" fill="{BLUE}" fill-opacity=".15"/>'
            f'<rect class="gr" x="170" y="{yy}" width="{bw}" height="20" rx="4" fill="{PINK if i % 2 else BLUE}"/>'
            f'<text x="484" y="{yy+15}" class="t">{pct:.0f}%</text>')
if more:
    mb1 += f'<text x="44" y="{96 + len(top) * 44 + 10}" class="t s">{escape(more[:44])}</text>'
h1 = 96 + max(len(top), 1) * 44 + 16 + (28 if more else 0)
mb2 = ""
for i, (lab, v) in enumerate(nums):
    cx, cy = 44 + (i % 2) * 280, 92 + (i // 2) * 92
    mb2 += f'<text x="{cx}" y="{cy+36}" class="n">{escape(str(v))}</text><text x="{cx}" y="{cy+62}" class="t s">{lab}</text>'
y2 = 20 + h1 + 24
mb3 = ""
for i, s in enumerate(starred):
    yy = 96 + i * 34
    mb3 += (f'<text x="44" y="{yy}" class="t">★ {escape(s["full_name"][:30])}</text>'
            f'<text x="456" y="{yy}" class="t">{s["stargazers_count"]:,}★</text>')
h2 = 270
y3 = y2 + h2 + 24
h3 = 96 + max(len(starred), 1) * 34 + 8
MH = y3 + h3 + 24


def mcard(y, h, title, body, i):
    return card(20, y, 560, h, title, f'<g transform="translate(0 {y - 20})">{body}</g>', i)


MCSS = CSS.replace("font:700 15px", "font:700 17px").replace(".s{font-size:13px}", ".s{font-size:14px}")
msvg = frame(MW, MH, LABEL, "Dashboard de status (versão estreita)", MCSS,
             mcard(20, h1, "LINGUAGENS", mb1, 0) + mcard(y2, h2, "NÚMEROS", mb2, 1) + mcard(y3, h3, "SALVOS", mb3, 2))
open(OUT.replace(".svg", "-mobile.svg"), "w", encoding="utf-8").write(msvg)
print("ok mobile", OUT.replace(".svg", "-mobile.svg"))
