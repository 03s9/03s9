"""Header que acompanha o dia em São Paulo: tinta, astro (sol/lua), estrelas e saudação por fase.

O template (assets/header.svg, com fontes embutidas) não muda; este script só injeta camadas.
O workflow header.yml roda nas viradas de fase (00h, 06h, 12h, 18h BRT). Só stdlib.

Uso: python3 scripts/gen_header.py <template.svg> <saida.svg> [hora 0-23, padrão = agora em SP]
"""
import sys
from datetime import datetime
from typing import NamedTuple
from zoneinfo import ZoneInfo

from cardkit import BLUE, CREAM, CSS as KIT_CSS, sparkles


class Phase(NamedTuple):
    start: int      # hora BRT em que a fase começa
    greeting: str
    tint: str       # cor sobre o rosa
    tint_op: float
    astro: str      # "sun" | "moon"
    stars: int


PHASES = (
    Phase(0, "LATE NIGHT IN SÃO PAULO · QUIET COMPILES", BLUE, .3, "moon", 14),
    Phase(6, "GOOD MORNING FROM SÃO PAULO · COFFEE + PIPELINES", CREAM, .14, "sun", 0),
    Phase(12, "GOOD AFTERNOON FROM SÃO PAULO · SHIPPING", CREAM, 0, "sun", 0),
    Phase(18, "GOOD EVENING FROM SÃO PAULO · CALM DEPLOYS", BLUE, .2, "moon", 9),
)

CSS = """.ray{transform-box:view-box;transform-origin:600px 62px;animation:ray 18s linear infinite}
@keyframes ray{to{transform:rotate(360deg)}}
.astro{animation:astro 6s ease-in-out infinite}@keyframes astro{50%{transform:translateY(-4px)}}
.dot{animation:dot 1.6s ease-in-out infinite}@keyframes dot{50%{opacity:.25}}
.pill{font-family:'S9',ui-monospace,monospace;font-weight:800;font-size:13px;fill:#FEF1CF;letter-spacing:1px}
@media (prefers-reduced-motion:reduce){.ray,.astro,.dot{animation:none}}"""


def phase_at(hour: int) -> Phase:
    return [p for p in PHASES if p.start <= hour][-1]


def astro(kind: str) -> str:
    if kind == "sun":
        rays = "".join(f'<rect x="597" y="30" width="6" height="12" rx="3" fill="{BLUE}" transform="rotate({a} 600 62)"/>'
                       for a in range(0, 360, 45))
        return f'<g class="astro"><g class="ray">{rays}</g><circle cx="600" cy="62" r="16" fill="{BLUE}"/></g>'
    return (f'<g class="astro"><mask id="cres"><rect width="1000" height="400" fill="#fff"/>'
            f'<circle cx="610" cy="54" r="18" fill="#000"/></mask>'
            f'<circle cx="600" cy="62" r="20" fill="{CREAM}" mask="url(#cres)"/></g>')


def layers(p: Phase) -> str:
    tint = f'<rect width="1000" height="400" rx="12" fill="{p.tint}" opacity="{p.tint_op}"/>' if p.tint_op else ""
    w = 40 + len(p.greeting) * 8.4
    pill = (f'<rect x="60" y="22" width="{w}" height="30" rx="4" fill="{BLUE}"/>'
            f'<circle class="dot" cx="76" cy="37" r="4" fill="{CREAM}"/>'
            f'<text x="88" y="42" class="pill">{p.greeting}</text>')
    # só na faixa livre entre o texto (termina em x≈495) e o círculo (começa em x≈690)
    stars = f'<g transform="translate(505 0)">{sparkles(180, 400, p.stars, seed=p.start)}</g>' if p.stars else ""
    return f"<style>{KIT_CSS}\n{CSS}</style>{tint}{stars}{astro(p.astro)}{pill}"


def render(template: str, p: Phase) -> str:
    anchor = '<text x="50" y="180" class="title">'
    if template.count(anchor) != 1:
        raise SystemExit(f"template sem âncora única: {anchor}")
    return template.replace(anchor, layers(p) + anchor)


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    hour = int(sys.argv[3]) if len(sys.argv) > 3 else datetime.now(ZoneInfo("America/Sao_Paulo")).hour
    p = phase_at(hour)
    with open(src, encoding="utf-8") as f:
        svg = render(f.read(), p)
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    print("ok", out, hour, p.greeting)
