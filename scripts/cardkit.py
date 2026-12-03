"""Cards com vida (SVG puro, roda dentro do <img> do GitHub): flutuam sobre a sombra, brilho atravessa,
barra de destaque pulsa, faíscas piscam no fundo navy. Só stdlib."""
import random

from palette import ACCENT, BG, INK, LINE, SHADOW, SURFACE

CSS = """.cf{animation:cf 5s ease-in-out infinite}
@keyframes cf{50%{transform:translate(-3px,-3px)}}
.bar{transform-box:fill-box;transform-origin:left;animation:bar 3.2s ease-in-out infinite}
@keyframes bar{50%{transform:scaleX(1.9)}}
.shn{animation:shn 7s ease-in-out infinite}
@keyframes shn{0%,62%{transform:translateX(0)}100%{transform:translateX(var(--w))}}
.spk{transform-box:fill-box;transform-origin:center;animation:spk 3s ease-in-out infinite}
@keyframes spk{0%,100%{opacity:0;transform:scale(.3) rotate(0)}50%{opacity:1;transform:scale(1) rotate(45deg)}}
.cur{animation:cur 1s steps(1) infinite}@keyframes cur{50%{opacity:0}}
.gr{transform-box:fill-box;transform-origin:left;animation:gr 1.4s cubic-bezier(.2,.8,.2,1)}
@keyframes gr{from{transform:scaleX(0)}}
@media (prefers-reduced-motion:reduce){.cf,.bar,.shn,.spk,.cur,.gr{animation:none}.spk{opacity:.7}}"""

DEFS = (f'<linearGradient id="shine" x1="0" y1="0" x2="1" y2=".25">'
        f'<stop offset="0" stop-color="{ACCENT}" stop-opacity="0"/><stop offset=".5" stop-color="{ACCENT}" stop-opacity=".16"/>'
        f'<stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="cface" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="{SURFACE}"/>'
        f'<stop offset="1" stop-color="{BG}"/></linearGradient>')  # face do card: superfície que afunda no fundo


def card(x, y, w, h, title, body, i=0, rx=10, title_y=40, bar_y=52):
    """Sombra fixa + face que flutua; `i` escalona os tempos e nomeia o clipPath."""
    return (f'<rect x="{x+8}" y="{y+8}" width="{w}" height="{h}" rx="{rx}" fill="{SHADOW}"/>'
            f'<g class="cf" style="animation-delay:{-i * 1.3:.1f}s">'
            f'<clipPath id="cc{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/></clipPath>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#cface)" stroke="{LINE}" stroke-width="2"/>'
            f'<g clip-path="url(#cc{i})"><rect class="shn" x="{x-140}" y="{y}" width="110" height="{h}" fill="url(#shine)" '
            f'style="--w:{w+180}px;animation-delay:{i * 1.7:.1f}s"/></g>'
            + (f'<text x="{x+24}" y="{y+title_y}" class="h">{title}</text>'
               f'<rect class="bar" x="{x+24}" y="{y+bar_y}" width="48" height="4" fill="{ACCENT}" style="animation-delay:{-i * .8:.1f}s"/>'
               if title else "")
            + f'{body}</g>')


def sparkles(w, h, n=26, seed=9):
    """Faíscas de 4 pontas espalhadas; desenhe antes dos cards (só aparecem no fundo)."""
    rnd, out = random.Random(seed), ""
    for _ in range(n):
        x, y, s = rnd.randint(6, w - 6), rnd.randint(6, h - 6), rnd.choice([4, 5, 6, 8])
        out += (f'<path class="spk" d="M{x} {y-s}Q{x} {y} {x+s} {y}Q{x} {y} {x} {y+s}Q{x} {y} {x-s} {y}Q{x} {y} {x} {y-s}z" '
                f'fill="{INK}" style="animation-delay:{rnd.uniform(0, 3):.1f}s;animation-duration:{rnd.uniform(2.4, 4.2):.1f}s"/>')
    return out


def frame(w, h, label, title, css, body, sparks=26):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">'
            f'<title>{title}</title><defs>{DEFS}{PHOTO_DEFS}</defs><style>{CSS}\n{PHOTO_CSS}\n{css}</style>'
            f'<rect width="{w}" height="{h}" rx="12" fill="{BG}"/>{sparkles(w, h, sparks)}{body}</svg>\n')


PHOTO_CSS = """.kb{transform-box:fill-box;transform-origin:center;animation:kb 18s ease-in-out infinite alternate}
@keyframes kb{to{transform:scale(1.08) translate(-1.5%,-1%)}}
.bob{animation:bob 7s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-6px) rotate(.4deg)}}
@media (prefers-reduced-motion:reduce){.kb,.bob{animation:none}}"""


def photo(x, y, w, h, href, i=0, rx=10, scrim=True, rot=0, bob=False):
    """Foto recortada (slice) com moldura, sombra e zoom lento; `i` nomeia o clipPath."""
    g = f' transform="rotate({rot} {x + w / 2:.0f} {y + h / 2:.0f})"' if rot else ""
    fade = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#pscrim)"/>' if scrim else "")
    inner = (f'<rect x="{x+8}" y="{y+8}" width="{w}" height="{h}" rx="{rx}" fill="{SHADOW}"/>'
             f'<clipPath id="ph{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/></clipPath>'
             f'<g clip-path="url(#ph{i})"><image class="kb" style="animation-delay:{-i * 4}s" x="{x}" y="{y}" width="{w}" height="{h}" '
             f'preserveAspectRatio="xMidYMid slice" href="{href}"/></g>{fade}'
             f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="none" stroke="{LINE}" stroke-width="2"/>')
    inner = f'<g class="bob" style="animation-delay:{-i * 2.3:.1f}s">{inner}</g>' if bob else inner
    return f"<g{g}>{inner}</g>"


PHOTO_DEFS = (f'<linearGradient id="pscrim" x1="0" y1="0" x2="0" y2="1"><stop offset=".55" stop-color="{BG}" stop-opacity="0"/>'
              f'<stop offset="1" stop-color="{BG}" stop-opacity=".55"/></linearGradient>')
