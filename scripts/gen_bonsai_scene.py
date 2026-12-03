"""Compõe assets/generated/bonsai-scene.svg: bonsai (do git-bonsai) num cenário OUTLOUD.

Uso: python3 scripts/gen_bonsai_scene.py [bonsai.svg] [saida.svg]
O bonsai.svg embute um PNG 768x768 transparente; recortamos a árvore e a animamos (balanço + pétalas).
Cenário em pixel art (bordas em degrau, crispEdges) para combinar com a árvore: lua com halo,
montanhas em camadas e chão com grama, sem a tábua creme antiga.
"""
import pathlib, random, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets/generated/bonsai.svg"
OUT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "assets/generated/bonsai-scene.svg"
BLUE, CREAM, PINK, NAVY = "#0032A8", "#FEF1CF", "#FC3B7F", "#061A63"
W, H = 1000, 420
GROUND = 352  # linha onde o pé do vaso encosta
CROP = (200, 320, 370, 380)  # x, y, w, h dentro dos 768x768 (ajustado ao bonsai atual)
# vaso fica parado e só a árvore balança: corta o PNG na linha da terra (SOIL, em px do PNG)
SOIL = 588
K = 350 / CROP[3]  # escala uniforme PNG -> cena (a mesma do recorte antigo de 360x350)
IMG_X = 380 + (360 - CROP[2] * K) / 2
SPLIT_Y = 20 + (SOIL - CROP[1]) * K
MOON = (860, 96, 38)  # cx, cy, r
TEXT_BOX = (30, 50, 330, 165)  # área do título, sem estrelas
href = re.search(r'href="(data:image/png;base64,[^"]+)"', SRC.read_text()).group(1)
rnd = random.Random(11)


def free(x, y):
    tx0, ty0, tx1, ty1 = TEXT_BOX
    mx, my, mr = MOON
    return not (tx0 <= x <= tx1 and ty0 <= y <= ty1) and (x - mx) ** 2 + (y - my) ** 2 > (mr + 34) ** 2


def stepped_ridge(base, amp, seed, step=10):
    """Silhueta em degraus (pixel art): soma de 'ondas' discretas, fechada até o chão."""
    r = random.Random(seed)
    peaks = [(r.randint(0, W), r.randint(amp // 2, amp), r.randint(90, 200)) for _ in range(6)]
    pts, x = [f"M0,{H}"], 0
    while x <= W:
        h = max(max(0, ph - abs(x - px) * ph / pw) for px, ph, pw in peaks)
        y = base - int(h) // step * step
        pts.append(f"L{x},{y} L{x + step},{y}")
        x += step
    pts.append(f"L{W},{H} Z")
    return " ".join(pts)


star_pts = []
while len(star_pts) < 55:
    x, y = rnd.randint(10, W - 10), rnd.randint(8, 240)
    if free(x, y):
        star_pts.append((x, y))
stars = "".join(
    f'<rect class="tw" style="animation-delay:-{rnd.uniform(0, 5):.1f}s;animation-duration:{rnd.uniform(3, 6):.1f}s" '
    f'x="{x}" y="{y}" width="{s}" height="{s}" fill="{CREAM}"/>'
    for x, y in star_pts for s in [rnd.choice([2, 2, 2, 3])])
sparkles = "".join(  # estrelas maiores em cruz, piscando devagar
    f'<g class="tw" style="animation-duration:{d}s" fill="{CREAM}"><rect x="{x - 1}" y="{y - 5}" width="3" height="11"/>'
    f'<rect x="{x - 5}" y="{y - 1}" width="11" height="3"/></g>'
    for x, y, d in [(520, 46, 5), (700, 150, 7), (968, 210, 6), (412, 210, 8)])

mx, my, mr = MOON
moon = (
    f'<circle cx="{mx}" cy="{my}" r="{mr + 60}" fill="url(#halo)"/>'
    f'<g shape-rendering="crispEdges">'
    + "".join(  # disco em pixels de 4px para casar com a árvore
        f'<rect x="{mx + dx}" y="{my + dy}" width="4" height="4" fill="{CREAM}"/>'
        for dx in range(-mr, mr, 4) for dy in range(-mr, mr, 4)
        if (dx + 2) ** 2 + (dy + 2) ** 2 <= mr * mr)
    + "".join(  # crateras
        f'<rect x="{mx + cx}" y="{my + cy}" width="{w}" height="{h}" fill="#EAD7A6"/>'
        for cx, cy, w, h in [(-18, -14, 12, 8), (6, 8, 16, 12), (-10, 14, 8, 8), (14, -20, 8, 4), (-26, 4, 4, 8)])
    + "</g>"
)
cloud = "".join(  # nuvens em pixels atravessando o céu devagar (posição base visível sem animação)
    f'<g class="cl" style="animation-duration:{d}s;animation-delay:-{dl}s" fill="{CREAM}" opacity="{o}" shape-rendering="crispEdges">'
    f'<rect x="{x}" y="{y + 8}" width="96" height="8"/><rect x="{x + 16}" y="{y}" width="48" height="8"/>'
    f'<rect x="{x + 24}" y="{y + 16}" width="56" height="6"/></g>'
    for x, y, d, dl, o in [(640, 120, 90, 30, .45), (560, 40, 120, 80, .3)])

WATER = GROUND + 28  # linha d'água; a rocha fica acima dela
# rocha em linhas de 4px: (x0, x1) por linha, de cima para baixo (topo plano para o vaso, bojo, entra na água)
ROCK = [(400, 720), (388, 732), (380, 740), (374, 748), (370, 752), (368, 756), (370, 752)]


def rock_rows(mirror=False):
    out = []
    for i, (x0, x1) in enumerate(ROCK):
        y = 2 * WATER - (GROUND + 4 * i + 4) if mirror else GROUND + 4 * i  # espelho em relação à linha d'água
        base = "#2BD5A2" if i == 0 else "#1FA67E" if i == 1 else "#3E3D86" if i < 4 else "#2C2B6C"
        out.append(f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="4" fill="{base}"{' opacity=".22"' if mirror else ""}/>')
    return "".join(out)


rr = random.Random(5)
island = (
    rock_rows()
    + "".join(  # textura: realces no lado iluminado (direita, lua) e sombras à esquerda
        f'<rect x="{x}" y="{GROUND + 8 + 4 * rr.randint(0, 3)}" width="{rr.choice([4, 8, 12])}" height="4" '
        f'fill="{"#55559E" if x > 560 else "#25245E"}"/>' for x in range(384, 744, 18))
    + f'<rect x="{ROCK[3][1] - 8}" y="{GROUND + 12}" width="8" height="12" fill="#6262AE"/>'  # aresta iluminada pela lua
    + rock_rows(mirror=True)  # reflexo invertido na água
)
grass = "".join(
    f'<rect x="{x}" y="{GROUND - h}" width="4" height="{h}" fill="{c}"/>'
    for x, h, c in [(rnd.randrange(396, 724, 4), rnd.choice([4, 4, 8]), rnd.choice(["#2BD5A2", "#1FA67E"])) for _ in range(26)]
    if not 416 <= x <= 704)  # tufos só nas bordas da ilha, fora do vaso
glints = "".join(  # reflexo da lua e do horizonte rosa na água
    f'<rect class="gl" x="{x}" y="{y}" width="{w}" height="3" fill="{c}" opacity="{o}" style="animation-delay:-{dl}s"/>'
    for x, y, w, c, o, dl in
    [(MOON[0] - 30, WATER + 10, 60, CREAM, .7, 0), (MOON[0] - 20, WATER + 20, 40, CREAM, .55, 1), (MOON[0] - 36, WATER + 30, 72, CREAM, .4, 2),
     (MOON[0] - 14, WATER + 42, 28, CREAM, .35, 3), (MOON[0] - 24, WATER + 52, 48, CREAM, .25, 1.5),
     (90, WATER + 14, 70, PINK, .35, 2.5), (220, WATER + 34, 50, PINK, .25, .5), (300, WATER + 8, 40, CREAM, .2, 1),
     (790, WATER + 8, 30, PINK, .3, 3.5), (150, WATER + 50, 36, CREAM, .15, 2)])
fireflies = "".join(
    f'<rect class="ff" x="{x}" y="{y}" width="3" height="3" fill="#FFE98A" '
    f'style="animation-duration:{d}s;animation-delay:-{dl}s"/>'
    for x, y, d, dl in [(180, 318, 7, 0), (262, 290, 9, 3), (790, 300, 8, 5), (880, 326, 10, 2), (95, 300, 11, 6)])
petals = "".join(
    f'<rect class="pt" x="{x}" y="-10" width="6" height="4" fill="{c}" '
    f'style="--dx:{dx}px;animation-duration:{d}s;animation-delay:-{dl:.1f}s"/>'
    for x, dx, d, dl, c in [(300, 140, 11, 0, PINK), (380, 120, 13, 4, CREAM), (470, 160, 12, 7, PINK), (560, 110, 14, 2, CREAM),
                            (640, 150, 10, 9, PINK), (720, 100, 15, 5, CREAM), (420, 130, 12, 10, PINK), (600, 170, 13, 1, PINK)])

label = "Bonsai em pixel art que cresce com o histórico do GitHub, balançando ao vento sob a lua e um céu estrelado"
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">
<title>{label}</title>
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NAVY}"/><stop offset=".55" stop-color="{BLUE}"/><stop offset=".9" stop-color="{PINK}"/></linearGradient>
<radialGradient id="halo"><stop offset=".35" stop-color="{CREAM}" stop-opacity=".35"/><stop offset="1" stop-color="{CREAM}" stop-opacity="0"/></radialGradient>
<linearGradient id="ground" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B1F78"/><stop offset="1" stop-color="{NAVY}"/></linearGradient>
<image id="tree" width="768" height="768" style="image-rendering:pixelated" href="{href}"/>
<clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath>
</defs>
<style>
.m{{font-family:'Courier New',ui-monospace,monospace;fill:{CREAM}}}
.tw{{animation:tw 4s ease-in-out infinite}}@keyframes tw{{50%{{opacity:.25}}}}
.sway{{transform-origin:560px {SPLIT_Y:.0f}px;animation:sw 6s ease-in-out infinite alternate}}
@keyframes sw{{from{{transform:rotate(-1.4deg)}}to{{transform:rotate(1.4deg)}}}}
.cl{{animation:cl 90s linear infinite}}@keyframes cl{{from{{transform:translateX(-760px)}}to{{transform:translateX(480px)}}}}
.gl{{animation:gl 3s ease-in-out infinite alternate}}@keyframes gl{{to{{transform:translateX(6px);opacity:.1}}}}
.ff{{animation:ff 8s ease-in-out infinite alternate}}@keyframes ff{{0%{{transform:translate(0,0);opacity:.2}}50%{{opacity:1}}100%{{transform:translate(26px,-18px);opacity:.3}}}}
.pt{{animation:pt 12s linear infinite}}
@keyframes pt{{0%{{transform:translate(0,0) rotate(0);opacity:0}}8%{{opacity:.9}}92%{{opacity:.9}}100%{{transform:translate(var(--dx),{H + 20}px) rotate(300deg);opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.tw,.sway,.pt,.cl,.ff,.gl{{animation:none}}.pt{{opacity:0}}}}
</style>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="url(#sky)"/>
{stars}{sparkles}
{moon}
{cloud}
<path d="{stepped_ridge(GROUND, 120, 3)}" fill="#3A2A8C" opacity=".55" shape-rendering="crispEdges"/>
<path d="{stepped_ridge(WATER, 70, 8)}" fill="#1A2280" opacity=".9" shape-rendering="crispEdges"/>
<rect y="{WATER}" width="{W}" height="{H - WATER}" fill="url(#ground)"/>
<rect y="{WATER}" width="{W}" height="2" fill="{PINK}" opacity=".45"/>
<g shape-rendering="crispEdges">{glints}{island}{grass}</g>
<rect x="420" y="{GROUND}" width="280" height="3" fill="#000" opacity=".3"/>
{fireflies}
</g>
<text class="m" x="48" y="92" font-size="30" font-weight="900" letter-spacing="3">BONSAI</text>
<text class="m" x="48" y="122" font-size="17" font-weight="700">cresce com o meu</text><text class="m" x="48" y="146" font-size="17" font-weight="700">histórico no GitHub</text>
<svg x="{IMG_X:.1f}" y="{SPLIT_Y:.1f}" width="{CROP[2] * K:.1f}" height="{(CROP[1] + CROP[3] - SOIL) * K:.1f}" viewBox="{CROP[0]} {SOIL} {CROP[2]} {CROP[1] + CROP[3] - SOIL}"><use href="#tree"/></svg>
<g class="sway"><svg x="{IMG_X:.1f}" y="20" width="{CROP[2] * K:.1f}" height="{(SOIL + 1 - CROP[1]) * K:.1f}" viewBox="{CROP[0]} {CROP[1]} {CROP[2]} {SOIL + 1 - CROP[1]}"><use href="#tree"/></svg></g>
{petals}
</svg>
'''
OUT.write_text(svg)
print("ok", OUT, f"{W}x{H}", len(svg) // 1024, "KB")
