"""Compõe assets/generated/bonsai-scene.svg: bonsai do git-bonsai num cenário noturno + card com números reais.

Uso: GH_TOKEN=... python3 scripts/gen_bonsai_scene.py [usuario] [bonsai.png] [saida.svg]
O recorte sai da transparência do PNG (acompanha o crescimento); vaso fica parado e só a árvore balança.
Sem GH_TOKEN (ou se a API falhar) o card mostra só o texto.
"""
import base64, json, os, pathlib, random, sys, urllib.request
from datetime import date, timedelta

from cardkit import DEFS, CSS as CARD_CSS, card
from palette import ACCENT, BG, DEEP, INK, LINE, MUTED, SHADOW, SURFACE
from pngread import decode

ROOT = pathlib.Path(__file__).resolve().parent.parent
USER = sys.argv[1] if len(sys.argv) > 1 else "03s9"
SRC = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "assets/generated/bonsai.png"
OUT = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else ROOT / "assets/generated/bonsai-scene.svg"
W, H, TABLE_Y = 1000, 420, 356       # TABLE_Y: onde os pés do vaso encostam
SCALE, CX = 0.95, 660                 # escala do PNG 768px e centro horizontal do vaso na cena
rnd = random.Random(11)


def plant_geometry(png: bytes):
    """bbox opaco + linha da borda do vaso (maior salto de largura de baixo para cima) + centro do tronco."""
    w, h, rows = decode(png)
    cnt = [sum(1 for p in r if p[3]) for r in rows]
    ys = [y for y in range(h) if cnt[y]]
    top, bottom = ys[0], ys[-1]
    xs = [x for y in ys for x in (next(i for i, p in enumerate(rows[y]) if p[3]), max(i for i, p in enumerate(rows[y]) if p[3]))]
    rim = max((y for y in range(top + 1, bottom) if cnt[y] > 150 and cnt[y] > 2.5 * max(cnt[y - 1], 1)), default=bottom - 80)
    trunk = [x for x, p in enumerate(rows[rim - 2]) if p[3]] or [w // 2]
    pot = [x for x, p in enumerate(rows[rim + 8]) if p[3]] or [min(xs), max(xs)]
    return dict(top=top, bottom=bottom, left=min(xs), right=max(xs), rim=rim,
                trunk=(trunk[0] + trunk[-1]) / 2, pot_l=pot[0], pot_r=pot[-1])


def stats():
    tok = os.environ.get("GH_TOKEN")
    if not tok:
        return None
    q = '{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}' % USER
    try:
        req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": q}).encode(),
                                     headers={"Authorization": f"Bearer {tok}", "User-Agent": "profile-bonsai"})
        cal = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    except Exception as e:  # cena sai mesmo sem números
        print("stats indisponíveis:", e)
        return None
    days = {d["date"]: d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]}
    best = run = 0
    for k in sorted(days):
        run = run + 1 if days[k] else 0; best = max(best, run)
    d = date.today()
    if not days.get(d.isoformat()):
        d -= timedelta(days=1)  # hoje ainda pode estar vazio sem quebrar a sequência
    cur = 0
    while days.get(d.isoformat()):
        cur += 1; d -= timedelta(days=1)
    return cal["totalContributions"], cur, best


png = SRC.read_bytes()
g = plant_geometry(png)
href = "data:image/png;base64," + base64.b64encode(png).decode()
ox = CX - (g["pot_l"] + g["pot_r"]) / 2 * SCALE       # PNG -> cena: X = ox + x*S, Y = oy + y*S
oy = TABLE_Y - (g["bottom"] + 1) * SCALE
X = lambda x: ox + x * SCALE
Y = lambda y: oy + y * SCALE
rim_y, pivot_x = Y(g["rim"]), X(g["trunk"])
img = f'<image x="{ox:.1f}" y="{oy:.1f}" width="{768 * SCALE:.1f}" height="{768 * SCALE:.1f}" style="image-rendering:pixelated" href="{href}"/>'
if Y(g["top"]) < 8:
    print("aviso: copa encostando no topo; reduza SCALE")

st = stats()
lines = [("cresce com o meu", "t"), ("histórico no GitHub", "t")]
if st:
    lines += [(f"{st[0]:,}".replace(",", ".") + " contribuições/12m", "t n"), (f"sequência: {st[1]} d · recorde {st[2]} d", "t n")]
body = "".join(f'<text x="48" y="{120 + i * 28}" class="{c}">{t}</text>' for i, (t, c) in enumerate(lines))
info = card(24, 24, 330, 86 + len(lines) * 28, "BONSAI", body, 0, 10, 40, 50)

stars = "".join(
    f'<circle class="tw" style="animation-delay:-{rnd.uniform(0, 5):.1f}s;animation-duration:{rnd.uniform(3, 6):.1f}s" '
    f'cx="{rnd.randint(10, W - 10)}" cy="{rnd.randint(8, 260)}" r="{rnd.choice([1, 1, 1.5, 2])}" fill="{INK}"/>' for _ in range(60))
flies = "".join(
    f'<circle class="ff" cx="{X(g["left"]) + rnd.uniform(0, (g["right"] - g["left"]) * SCALE):.0f}" '
    f'cy="{Y(g["top"]) + rnd.uniform(10, (g["rim"] - g["top"]) * SCALE):.0f}" r="2.4" fill="{ACCENT}" '
    f'style="animation-delay:-{rnd.uniform(0, 6):.1f}s;animation-duration:{rnd.uniform(5, 8):.1f}s;--dx:{rnd.randint(-26, 26)}px;--dy:{rnd.randint(-22, 10)}px"/>'
    for _ in range(9))
petals = "".join(
    f'<ellipse class="pt" cx="{x}" cy="-10" rx="5" ry="3" fill="{c}" '
    f'style="--dx:{dx}px;animation-duration:{d}s;animation-delay:-{dl:.1f}s"/>'
    for x, dx, d, dl, c in [(430, 140, 11, 0, ACCENT), (500, 120, 13, 4, INK), (580, 160, 12, 7, ACCENT), (650, 110, 14, 2, INK),
                            (720, 150, 10, 9, ACCENT), (790, 100, 15, 5, INK), (540, 130, 12, 10, ACCENT), (690, 170, 13, 1, MUTED)])
tw = (g["pot_r"] - g["pot_l"]) * SCALE + 90
table = (f'<rect x="{CX - tw / 2 + 6:.0f}" y="{TABLE_Y + 6}" width="{tw:.0f}" height="20" rx="5" fill="{SHADOW}"/>'
         f'<rect x="{CX - tw / 2:.0f}" y="{TABLE_Y}" width="{tw:.0f}" height="20" rx="5" fill="{SURFACE}" stroke="{LINE}" stroke-width="2"/>'
         f'<rect x="{CX - tw / 2 + 24:.0f}" y="{TABLE_Y + 20}" width="14" height="{H - TABLE_Y - 38}" fill="{LINE}"/>'
         f'<rect x="{CX + tw / 2 - 38:.0f}" y="{TABLE_Y + 20}" width="14" height="{H - TABLE_Y - 38}" fill="{LINE}"/>')

label = "Bonsai em pixel art que cresce com o histórico do GitHub, balançando ao vento sob um céu estrelado"
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">
<title>{label}</title>
<defs>{DEFS}<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{DEEP}"/><stop offset=".65" stop-color="{BG}"/><stop offset="1" stop-color="{SURFACE}"/></linearGradient>
<radialGradient id="glow"><stop offset=".45" stop-color="{ACCENT}" stop-opacity=".3"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>
<mask id="cres"><circle cx="880" cy="88" r="36" fill="#fff"/><circle cx="896" cy="76" r="32" fill="#000"/></mask>
<clipPath id="treeclip"><rect x="0" y="0" width="{W}" height="{rim_y + 1:.1f}"/></clipPath>
<clipPath id="potclip"><rect x="0" y="{rim_y + 1:.1f}" width="{W}" height="{H}"/></clipPath></defs>
<style>{CARD_CSS}
.h{{font:900 26px 'Courier New',ui-monospace,monospace;fill:{INK};letter-spacing:2px}}.t{{font:700 15px 'Courier New',ui-monospace,monospace;fill:{INK}}}.n{{font-size:14px}}
.tw{{animation:tw 4s ease-in-out infinite}}@keyframes tw{{50%{{opacity:.25}}}}
.sway{{transform-origin:{pivot_x:.1f}px {rim_y:.1f}px;animation:sw 6s ease-in-out infinite alternate}}
@keyframes sw{{from{{transform:rotate(-1.6deg)}}to{{transform:rotate(1.6deg)}}}}
.ff{{animation:ff 6s ease-in-out infinite}}@keyframes ff{{0%,100%{{opacity:0;transform:translate(0,0)}}50%{{opacity:1;transform:translate(var(--dx),var(--dy))}}}}
.mg{{transform-box:fill-box;transform-origin:center;animation:mg 5s ease-in-out infinite}}@keyframes mg{{50%{{transform:scale(1.12);opacity:.7}}}}
.pt{{animation:pt 12s linear infinite}}
@keyframes pt{{0%{{transform:translate(0,0) rotate(0);opacity:0}}8%{{opacity:.9}}92%{{opacity:.9}}100%{{transform:translate(var(--dx),{H + 20}px) rotate(300deg);opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.tw,.sway,.pt,.ff,.mg{{animation:none}}.pt,.ff{{opacity:0}}}}
</style>
<rect width="{W}" height="{H}" rx="14" fill="url(#sky)"/>
{stars}
<circle class="mg" cx="880" cy="88" r="70" fill="url(#glow)"/><circle cx="880" cy="88" r="36" fill="{INK}" mask="url(#cres)"/>
{info}
{table}
<g clip-path="url(#potclip)">{img}</g>
<g clip-path="url(#treeclip)"><g class="sway">{img}</g></g>
{flies}
{petals}
</svg>
'''
OUT.write_text(svg)
print("ok", OUT, f"{W}x{H}", len(svg) // 1024, "KB", {k: round(v) for k, v in g.items()}, st)
