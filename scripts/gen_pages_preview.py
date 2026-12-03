"""Gera assets/pages-preview.svg: janela de navegador com o print do GitHub Pages (https://03s9.github.io/03s9/).

Uso: python3 scripts/gen_pages_preview.py <print.jpg>   (print 1280x760 do site, ex.: Chrome --headless --screenshot)
"""
import base64, pathlib, sys

from cardkit import frame
from palette import ACCENT as P, BG, DEEP, INK, LINE as B, SHADOW, SURFACE as C

A = pathlib.Path(__file__).resolve().parent.parent / "assets"
img = base64.b64encode(pathlib.Path(sys.argv[1]).read_bytes()).decode()
W, H, X, Y, IW = 1000, 660, 40, 34, 920
IH = round(IW * 760 / 1280)
css = (".u{font:700 15px 'Courier New',ui-monospace,monospace;fill:%s}.cta{font:900 16px 'Courier New',ui-monospace,monospace;fill:%s;letter-spacing:1px}"
       ".win{animation:win 6s ease-in-out infinite}@keyframes win{50%%{transform:translateY(-5px)}}"
       ".ptr{animation:ptr 7s ease-in-out infinite}@keyframes ptr{0%%,100%%{transform:translate(0,0)}40%%{transform:translate(-260px,-150px)}"
       "60%%{transform:translate(-260px,-150px) scale(.9)}}"
       ".dot{animation:dot 2.4s ease-in-out infinite}@keyframes dot{50%%{opacity:.35}}"
       "@media (prefers-reduced-motion:reduce){.win,.ptr,.dot{animation:none}}") % (INK, BG)
body = (f'<rect x="{X+8}" y="{Y+8}" width="{IW}" height="{IH+52}" rx="12" fill="{SHADOW}"/>'
        f'<g class="win"><rect x="{X}" y="{Y}" width="{IW}" height="{IH+52}" rx="12" fill="{C}" stroke="{B}" stroke-width="2"/>'
        + "".join(f'<circle class="dot" style="animation-delay:{i * .3}s" cx="{X + 24 + i * 22}" cy="{Y + 26}" r="7" fill="{c}"/>'
                  for i, c in enumerate([P, B, P]))
        + f'<rect x="{X+100}" y="{Y+12}" width="420" height="28" rx="14" fill="{DEEP}" stroke="{B}" stroke-width="2"/>'
        f'<text x="{X+118}" y="{Y+31}" class="u">03s9.github.io/03s9</text>'
        f'<clipPath id="shot"><rect x="{X+2}" y="{Y+52}" width="{IW-4}" height="{IH-2}" rx="10"/></clipPath>'
        f'<image clip-path="url(#shot)" x="{X}" y="{Y+52}" width="{IW}" height="{IH}" href="data:image/jpeg;base64,{img}"/>'
        f'<line x1="{X}" y1="{Y+52}" x2="{X+IW}" y2="{Y+52}" stroke="{B}" stroke-width="2"/>'
        f'<rect x="{X+IW-230}" y="{Y+12}" width="210" height="28" rx="14" fill="{P}"/>'
        f'<text x="{X+IW-125}" y="{Y+32}" text-anchor="middle" class="cta">ABRIR O SITE ↗</text></g>'
        f'<g class="ptr"><path transform="translate(820 560)" d="M0 0l0 30 8-7 6 13 6-3-6-12 11-1z" fill="{INK}" stroke="{BG}" stroke-width="2.5" stroke-linejoin="round"/></g>')
(A / "pages-preview.svg").write_text(frame(W, H, "Prévia do GitHub Pages do perfil: 03s9.github.io/03s9", "Prévia do site", css, body, 20))
print("ok pages-preview", W, H)
