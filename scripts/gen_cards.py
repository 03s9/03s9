"""Gera os cards estáticos: about.svg, bento.svg, bento-mobile.svg e personal-toggle.svg (banner do dropdown).

Uso: python3 scripts/gen_cards.py && python3 scripts/fonts.py assets/{about,bento,bento-mobile,personal-toggle}.svg
"""
import pathlib
from html import escape

from cardkit import BLUE as B, CREAM as C, PINK as P, card, frame

A = pathlib.Path(__file__).resolve().parent.parent / "assets"
MONO = "'Courier New',ui-monospace,monospace"  # fonts.py troca pela família embutida


def lines(x, y0, step, items, cls="t", prefix="&gt; "):
    return "".join(f'<text x="{x}" y="{y0 + i * step}" class="{cls}">{prefix}{escape(t)}</text>' for i, t in enumerate(items))


FOCO = ["Pipelines de dados e extração de documentos", "Agentes com LangGraph e LangChain", "RAG e LLMs locais", "Motores nativos em Rust"]
STACK = ["Python · SQL · Polars · DuckDB", "Rust · Java · TypeScript · JavaScript", "FastAPI · Pydantic · Shell", "LangChain · LangGraph · RAG",
         "Docker · Cloudflare · DNS · CI/CD"]
AGORA = ["Indo para DevOps: Docker Compose, Cloudflare Tunnel, DNS e CI/CD.", "Aberto a conversar sobre dados, backend e automação com IA."]
ALT = "Foco, stack e agora"

# ---- sobre ----
ABOUT = ["Sou o Vitor. Trabalho com engenharia de dados,", "backend, IA e infra: pipelines, agentes, RAG,",
         "Docker, deploy, DNS e Cloudflare, e exploro", "motores de dados nativos em Rust. Fora do",
         "código: anime, mangá e música."]
about_body = lines(44, 70, 34, ABOUT, prefix="") + f'<rect class="cur" x="{44 + len(ABOUT[-1]) * 11.4 + 4:.0f}" y="192" width="11" height="18" fill="{P}"/>'
about = card(20, 20, 652, 230, "", about_body)
(A / "about.svg").write_text(frame(700, 270, " ".join(ABOUT), "Sobre", f".t{{font:700 19px {MONO};fill:{B}}}", about, 14))

# ---- bento desktop ----
css = (f".h{{font:900 28px {MONO};fill:{B};letter-spacing:2px}}.t{{font:700 15px {MONO};fill:{B}}}")
body = (card(20, 20, 470, 238, "FOCO", lines(44, 112, 28, FOCO), 0, 8, 44, 56)
        + card(510, 20, 470, 238, "STACK", lines(534, 112, 28, STACK), 1, 8, 44, 56)
        + card(20, 282, 960, 122, "AGORA", lines(44, 282 + 82, 26, AGORA, prefix="")
               + f'<rect class="cur" x="{44 + len(AGORA[-1]) * 9 + 4:.0f}" y="{282 + 95}" width="9" height="16" fill="{P}"/>', 2, 8, 40, 50))
(A / "bento.svg").write_text(frame(1000, 432, ALT, ALT, css, body))

# ---- bento mobile (coluna única) ----
MOB = [("FOCO", FOCO), ("STACK", STACK),
       ("AGORA", ["Indo para DevOps: Docker Compose,", "Cloudflare Tunnel, DNS e CI/CD.", "Aberto a conversar sobre dados,", "backend e automação com IA."])]
y, body = 20, ""
for i, (title, items) in enumerate(MOB):
    h = 74 + len(items) * 28
    body += card(20, y, 552, h, title, lines(44, y + 88, 28, items, prefix="" if title == "AGORA" else "&gt; "), i, 8)
    y += h + 24
css = f".h{{font:900 26px {MONO};fill:{B};letter-spacing:2px}}.t{{font:700 17px {MONO};fill:{B}}}"
(A / "bento-mobile.svg").write_text(frame(600, y, ALT, ALT, css, body))

# ---- banner do dropdown "Pessoal & gostos" ----
note = lambda x, y, d, s: (f'<g class="nt" style="animation-delay:{d}s;--x:{x}px;--y:{y}px"><g transform="scale({s})" fill="{C}">'
                           f'<ellipse cx="0" cy="12" rx="6" ry="4.5" transform="rotate(-20 0 12)"/><rect x="4.2" y="-10" width="2.4" height="22"/>'
                           f'<path d="M6.6 -10q8 3 6 12q-1-6-6-7z"/></g></g>')
banner_css = (f".h{{font:900 30px {MONO};fill:{B};letter-spacing:3px}}.t{{font:700 15px {MONO};fill:{B}}}"
              ".nt{opacity:0;animation:nt 6s ease-in-out infinite;transform:translate(var(--x),var(--y))}"
              "@keyframes nt{0%{opacity:0;transform:translate(var(--x),var(--y))}20%,70%{opacity:.95}"
              "100%{opacity:0;transform:translate(calc(var(--x) + 18px),calc(var(--y) - 46px)) rotate(14deg)}}"
              ".chev{animation:chev 1.6s ease-in-out infinite}@keyframes chev{50%{transform:translateY(5px)}}"
              ".ring{transform-box:fill-box;transform-origin:center;animation:ring 1.6s ease-out infinite}"
              f"@keyframes ring{{from{{opacity:.8;transform:scale(1)}}to{{opacity:0;transform:scale(1.7)}}}}"
              "@media (prefers-reduced-motion:reduce){.nt,.chev,.ring{animation:none}.nt{opacity:.8}}")
inner = (lines(44, 94, 0, ["anime · mangá · música  —  clique para abrir / fechar"], prefix="")
         + f'<circle class="ring" cx="910" cy="64" r="26" fill="none" stroke="{P}" stroke-width="3"/>'
         f'<circle cx="910" cy="64" r="26" fill="{B}"/>'
         f'<g class="chev"><path d="M898 58l12 12 12-12" fill="none" stroke="{C}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>')
banner = card(20, 16, 960, 100, "PESSOAL &amp; GOSTOS", inner, 0, 50, 40, 50)
notes = note(640, 108, 0, .9) + note(720, 120, 2, .7) + note(790, 104, 4, .8) + note(560, 116, 3, .6)
(A / "personal-toggle.svg").write_text(frame(1000, 136, "Pessoal e gostos: clique para abrir anime, mangá e música", "Pessoal &amp; gostos",
                                             banner_css, banner + notes, 18))
print("ok cards")
