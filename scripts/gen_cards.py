"""Gera os SVGs estáticos do perfil: header, about, bento(-mobile), moodboard, divider, personal-toggle e footer.

Uso: python3 scripts/gen_cards.py && python3 scripts/fonts.py assets/{header,about,bento,bento-mobile,moodboard,divider,personal-toggle,footer,btn-linkedin,btn-github}.svg
"""
import pathlib
from html import escape

from cardkit import card, frame, photo
from palette import ACCENT as P, BG, DEEP, INK as B, LINE, MUTED, SHADOW, SURFACE, img64

A = pathlib.Path(__file__).resolve().parent.parent / "assets"
MONO = "'Courier New',ui-monospace,monospace"  # fonts.py troca pela família embutida


def lines(x, y0, step, items, cls="t", prefix="&gt; "):
    return "".join(f'<text x="{x}" y="{y0 + i * step}" class="{cls}">{prefix}{escape(t)}</text>' for i, t in enumerate(items))


FOCO = ["Pipelines de dados e extração de documentos", "Agentes com LangGraph e LangChain", "RAG e LLMs locais", "Motores nativos em Rust"]
STACK = ["Python · SQL · Polars · DuckDB", "Rust · Java · TypeScript · JavaScript", "FastAPI · Pydantic · Docker · Shell", "LangChain · LangGraph · RAG"]
AGORA = ["Explorando motores de dados nativos e mineração de papers do arXiv.", "Aberto a conversar sobre dados, backend e automação com IA."]
ALT = "Foco, stack e agora"

# ---- sobre ----
ABOUT = ["Sou o Vitor. Trabalho com engenharia de dados,", "backend e ferramentas de IA: pipelines de dados,",
         "extração de documentos, agentes, RAG e LLMs", "locais, e exploro motores de dados nativos em",
         "Rust. Fora do código: anime, mangá e música."]
AX = 350  # card de texto à direita do urso polar
about_body = (lines(AX + 24, 70, 34, ABOUT, prefix="")
              + f'<rect class="cur" x="{AX + 24 + len(ABOUT[-1]) * 11.4 + 4:.0f}" y="192" width="11" height="18" fill="{P}"/>')
about = photo(20, 20, 310, 230, img64("polar-bear"), 0) + card(AX, 20, 630, 230, "", about_body, 1)
(A / "about.svg").write_text(frame(1000, 270, " ".join(ABOUT), "Sobre", f".t{{font:700 19px {MONO};fill:{B}}}", about, 14))

# ---- bento desktop ----
css = (f".h{{font:900 28px {MONO};fill:{B};letter-spacing:2px}}.t{{font:700 15px {MONO};fill:{B}}}")
body = (card(20, 20, 470, 210, "FOCO", lines(44, 112, 28, FOCO), 0, 8, 44, 56)
        + card(510, 20, 470, 210, "STACK", lines(534, 112, 28, STACK), 1, 8, 44, 56)
        + card(20, 254, 960, 122, "AGORA", lines(44, 254 + 82, 26, AGORA, prefix="")
               + f'<rect class="cur" x="{44 + len(AGORA[-1]) * 9 + 4:.0f}" y="{254 + 95}" width="9" height="16" fill="{P}"/>', 2, 8, 40, 50))
(A / "bento.svg").write_text(frame(1000, 404, ALT, ALT, css, body))

# ---- bento mobile (coluna única) ----
MOB = [("FOCO", FOCO), ("STACK", STACK),
       ("AGORA", ["Explorando motores de dados nativos", "e mineração de papers do arXiv.", "Aberto a conversar sobre dados,", "backend e automação com IA."])]
y, body = 20, ""
for i, (title, items) in enumerate(MOB):
    h = 74 + len(items) * 28
    body += card(20, y, 552, h, title, lines(44, y + 88, 28, items, prefix="" if title == "AGORA" else "&gt; "), i, 8)
    y += h + 24
css = f".h{{font:900 26px {MONO};fill:{B};letter-spacing:2px}}.t{{font:700 17px {MONO};fill:{B}}}"
(A / "bento-mobile.svg").write_text(frame(600, y, ALT, ALT, css, body))

# ---- banner do dropdown "Pessoal & gostos" ----
note = lambda x, y, d, s: (f'<g class="nt" style="animation-delay:{d}s;--x:{x}px;--y:{y}px"><g transform="scale({s})" fill="{P}">'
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
         f'<circle cx="910" cy="64" r="26" fill="{BG}" stroke="{P}" stroke-width="2"/>'
         f'<g class="chev"><path d="M898 58l12 12 12-12" fill="none" stroke="{B}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>')
# cavalo azul ocupa a ponta direita da pílula e some no navy por um degradê
horse = (f'<clipPath id="hz"><rect x="20" y="16" width="960" height="100" rx="50"/></clipPath>'
         f'<g clip-path="url(#hz)"><image class="kb" x="600" y="16" width="380" height="100" preserveAspectRatio="xMidYMid slice" href="{img64("horse-blue")}"/>'
         f'<rect x="600" y="16" width="380" height="100" fill="url(#hfade)"/></g>')
banner = card(20, 16, 960, 100, "PESSOAL &amp; GOSTOS", horse + inner, 0, 50, 40, 50)
notes = note(640, 108, 0, .9) + note(720, 120, 2, .7) + note(790, 104, 4, .8) + note(560, 116, 3, .6)
hfade = (f'<defs><linearGradient id="hfade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{SURFACE}"/>'
         f'<stop offset=".55" stop-color="{SURFACE}" stop-opacity=".25"/><stop offset="1" stop-color="{SURFACE}" stop-opacity="0"/></linearGradient></defs>')
(A / "personal-toggle.svg").write_text(frame(1000, 136, "Pessoal e gostos: clique para abrir anime, mangá e música", "Pessoal &amp; gostos",
                                             banner_css, hfade + banner + notes, 18))


def scene(w, h, label, css, body, defs=""):
    return frame(w, h, label, label, css, f"<defs>{defs}</defs>" + body, 22)


def fade(id_, x1, y1, x2, y2, stops):
    return (f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
            + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + "</linearGradient>")


def full_image(w, h, name, cid, extra=""):
    return (f'<clipPath id="{cid}"><rect width="{w}" height="{h}" rx="12"/></clipPath><g clip-path="url(#{cid})">'
            f'<image class="kb" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" href="{img64(name)}"/>{extra}</g>')


# ---- header: olhos nas nuvens com véu navy à esquerda para o texto ----
HW, HH = 1000, 340
hdefs = (fade("hl", 0, 0, 1, 0, [(0, DEEP, .94), (.42, DEEP, .7), (.78, DEEP, .05), (1, DEEP, 0)])
         + fade("hb", 0, 0, 0, 1, [(.6, BG, 0), (1, BG, .85)]))
hcss = (f".big{{font:900 128px {MONO};fill:{B};letter-spacing:4px}}.nm{{font:900 36px {MONO};fill:{B};letter-spacing:2px}}"
        f".rl{{font:700 15px {MONO};fill:{P};letter-spacing:1px}}.bt{{font:700 13px {MONO};fill:{B};letter-spacing:1px}}")
hbody = (full_image(HW, HH, "eyes-clouds", "hc", f'<rect width="{HW}" height="{HH}" fill="url(#hl)"/><rect width="{HW}" height="{HH}" fill="url(#hb)"/>')
         + '<text x="44" y="150" class="big">03S9</text><text x="48" y="200" class="nm">VITOR GÓNGORA</text>'
         + '<text x="48" y="232" class="rl">DATA ENGINEERING · BACKEND · AI TOOLING</text>'
         + f'<rect x="48" y="258" width="236" height="40" rx="20" fill="{SURFACE}" stroke="{P}" stroke-width="2"/>'
         + '<text x="166" y="283" text-anchor="middle" class="bt">EXPLORAR REPOSITÓRIOS</text>')
(A / "header.svg").write_text(scene(HW, HH, "03S9 — Vitor Góngora: data engineering, backend e AI tooling", hcss, hbody, hdefs))

# ---- moodboard: três fotos inclinadas flutuando ----
mcss = f".tg{{font:700 13px {MONO};fill:{MUTED};letter-spacing:2px}}"
mbody = ('<text x="30" y="34" class="tg">~/moodboard</text>'
         + photo(40, 60, 250, 250, img64("horse-painted"), 0, rot=-4, bob=True)
         + photo(330, 76, 360, 214, img64("knight"), 1, rot=2, bob=True)
         + photo(728, 70, 238, 200, img64("black-hole"), 2, rot=-3, bob=True))
(A / "moodboard.svg").write_text(scene(1000, 340, "Moodboard: cavalo pintado, cavaleiro em arte de dados e buraco negro azul", mcss, mbody))

# ---- divisor: faixa de água escura que some nas pontas ----
ddefs = fade("df", 0, 0, 1, 0, [(0, BG, 1), (.25, BG, 0), (.75, BG, 0), (1, BG, 1)])
(A / "divider.svg").write_text(scene(1000, 120, "Faixa de água escura com partículas de luz", "",
                                     full_image(1000, 120, "deep-water", "dc", '<rect width="1000" height="120" fill="url(#df)"/>'), ddefs))

# ---- rodapé: raios de luz no oceano ----
fdefs = fade("ff", 0, 0, 0, 1, [(0, BG, 1), (.35, BG, .2), (1, BG, .5)])
fcss = f".fb{{font:900 30px {MONO};fill:{B};letter-spacing:6px}}.fs{{font:700 14px {MONO};fill:{MUTED};letter-spacing:1px}}"
fbody = (full_image(1000, 240, "ocean-rays", "fc", '<rect width="1000" height="240" fill="url(#ff)"/>')
         + '<text x="500" y="150" text-anchor="middle" class="fb">03S9</text>'
         + '<text x="500" y="180" text-anchor="middle" class="fs">obrigado pela visita</text>')
(A / "footer.svg").write_text(scene(1000, 240, "Rodapé: raios de luz atravessando o oceano", fcss, fbody, fdefs))


def button(name, w, face, stroke, ink):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w + 6}" height="52" viewBox="0 0 {w + 6} 52" role="img" aria-label="{name}"><title>{name}</title>'
            f'<rect x="6" y="6" width="{w}" height="40" rx="20" fill="{SHADOW}"/>'
            f'<rect x="1" y="1" width="{w - 2}" height="38" rx="19" fill="{face}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{w / 2}" y="26" text-anchor="middle" font-family="{MONO}" font-weight="700" font-size="15" letter-spacing="1.5" fill="{ink}">{name}</text></svg>\n')


(A / "btn-linkedin.svg").write_text(button("LINKEDIN", 128, P, P, BG))
(A / "btn-github.svg").write_text(button("GITHUB", 106, SURFACE, LINE, B))
print("ok cards")
