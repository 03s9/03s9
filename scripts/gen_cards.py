"""Gera os SVGs estáticos do perfil: header, about, bento(-mobile), moodboard, divider, personal-toggle e footer.

Uso: python3 scripts/gen_cards.py && python3 scripts/fonts.py assets/{header,about,bento,bento-mobile,moodboard,divider,personal-toggle,footer,btn-linkedin,btn-github,boot,webbuttons}.svg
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
about_body = (lines(AX + 24, 80, 34, ABOUT, prefix="")
              + f'<rect class="cur" x="{AX + 24 + len(ABOUT[-1]) * 11.4 + 4:.0f}" y="202" width="11" height="18" fill="{P}"/>')
about = photo(20, 20, 310, 230, img64("polar-bear"), 0) + card(AX, 20, 630, 230, "", about_body, 1, file="sobre_mim.txt")
(A / "about.svg").write_text(frame(1000, 270, " ".join(ABOUT), "Sobre", f".t{{font:700 19px {MONO};fill:{B}}}", about, 14))

# ---- bento desktop ----
css = (f".h{{font:900 28px {MONO};fill:{B};letter-spacing:2px}}.t{{font:700 15px {MONO};fill:{B}}}")
body = (card(20, 20, 470, 210, "FOCO", lines(44, 118, 28, FOCO), 0, 8, 44, 56)
        + card(510, 20, 470, 210, "STACK", lines(534, 118, 28, STACK), 1, 8, 44, 56)
        + card(20, 254, 960, 136, "AGORA", lines(44, 254 + 96, 26, AGORA, prefix="")
               + f'<rect class="cur" x="{44 + len(AGORA[-1]) * 9 + 4:.0f}" y="{254 + 109}" width="9" height="16" fill="{P}"/>', 2, 8, 40, 50))
(A / "bento.svg").write_text(frame(1000, 418, ALT, ALT, css, body))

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
banner_css = (f".h{{font:900 24px {MONO};fill:{B};letter-spacing:1px}}.t{{font:700 15px {MONO};fill:{B}}}"
              ".nt{opacity:0;animation:nt 6s ease-in-out infinite;transform:translate(var(--x),var(--y))}"
              "@keyframes nt{0%{opacity:0;transform:translate(var(--x),var(--y))}20%,70%{opacity:.95}"
              "100%{opacity:0;transform:translate(calc(var(--x) + 18px),calc(var(--y) - 46px)) rotate(14deg)}}"
              ".chev{animation:chev 1.6s ease-in-out infinite}@keyframes chev{50%{transform:translateY(5px)}}"
              ".ring{transform-box:fill-box;transform-origin:center;animation:ring 1.6s ease-out infinite}"
              f"@keyframes ring{{from{{opacity:.8;transform:scale(1)}}to{{opacity:0;transform:scale(1.7)}}}}"
              f".mc{{font:900 10px {MONO};fill:{P};letter-spacing:1px}}"
              ".sv{animation:sv 1.8s steps(1) infinite}@keyframes sv{50%{opacity:.35}}"
              "@media (prefers-reduced-motion:reduce){.nt,.chev,.ring,.sv{animation:none}.nt{opacity:.8}}")
# cartão de memória (PS2): blocos de save piscando ao lado do texto
saves = "".join(f'<g class="sv" style="animation-delay:{k * .4}s"><rect x="{450 + k * 26}" y="36" width="20" height="20" rx="3" fill="{BG}" stroke="{P}" stroke-width="1.5"/>'
                f'<rect x="{455 + k * 26}" y="41" width="10" height="10" fill="{c}"/></g>' for k, c in enumerate([P, B, P]))
inner = (saves + '<text x="534" y="51" class="mc">MEMORY CARD · 8MB · 3 SAVES</text>'
         + lines(44, 94, 0, ["anime · mangá · música  —  clique para abrir / fechar"], prefix="")
         + f'<circle class="ring" cx="910" cy="64" r="26" fill="none" stroke="{P}" stroke-width="3"/>'
         f'<circle cx="910" cy="64" r="26" fill="{BG}" stroke="{P}" stroke-width="2"/>'
         f'<g class="chev"><path d="M898 58l12 12 12-12" fill="none" stroke="{B}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>')
# cavalo azul ocupa a ponta direita da pílula e some no navy por um degradê
horse = (f'<clipPath id="hz"><rect x="20" y="16" width="960" height="100" rx="50"/></clipPath>'
         f'<g clip-path="url(#hz)"><image class="kb" x="600" y="16" width="380" height="100" preserveAspectRatio="xMidYMid slice" href="{img64("horse-blue")}"/>'
         f'<rect x="600" y="16" width="380" height="100" fill="url(#hfade)"/></g>')
banner = card(20, 16, 960, 100, "PESSOAL &amp; GOSTOS", horse + inner, 0, 50, 40, 50, win=False)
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
hcss = (f".big{{font:900 128px {MONO};fill:url(#chrome);stroke:#01061A;stroke-width:2;paint-order:stroke;letter-spacing:4px}}.nm{{font:900 36px {MONO};fill:{B};letter-spacing:2px}}"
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
MARQ = "★ obrigado pela visita ★ volte sempre ★ feito com python, rust e café ★ best viewed in 1000px ★ y2k compliant ★ "
fcss += (".mq{animation:mq 26s linear infinite}@keyframes mq{to{transform:translateX(-50%)}}"
         f".mt{{font:700 13px {MONO};fill:{P};letter-spacing:1px}}@media (prefers-reduced-motion:reduce){{.mq{{animation:none}}}}")
# letreiro: texto repetido 2x e deslocado 50% para o loop não ter emenda
fbody += (f'<rect x="0" y="206" width="1000" height="26" fill="{BG}" fill-opacity=".75"/>'
          f'<clipPath id="mqc"><rect x="0" y="206" width="1000" height="26"/></clipPath><g clip-path="url(#mqc)"><g class="mq">'
          f'<text x="0" y="224" class="mt">{escape(MARQ * 4)}</text></g></g>')
(A / "footer.svg").write_text(scene(1000, 240, "Rodapé: raios de luz atravessando o oceano", fcss, fbody, fdefs))

# ---- boot: torres monocromáticas iluminadas por baixo, à moda do boot de console dos anos 2000 ----
import random as _r
rb = _r.Random(2)
towers = ""
for row in range(4):                      # fileiras de trás para frente: maiores e mais claras na frente
    depth = row / 3
    for col in range(16):
        tw = 22 + depth * 18; x = 20 + col * 62 + rb.uniform(-14, 14) + (row % 2) * 31
        ht = rb.uniform(14, 46) * (0.6 + depth); base = 168 + row * 12
        top = f"#{int(0x1E + depth * 0x50):02X}{int(0x3F + depth * 0x60):02X}{int(0x8F + depth * 0x60):02X}"
        towers += (f'<g class="tw2" style="animation-delay:{-rb.uniform(0, 6):.1f}s;animation-duration:{rb.uniform(5, 9):.1f}s">'
                   f'<rect x="{x:.0f}" y="{base - ht:.0f}" width="{tw:.0f}" height="{ht:.0f}" fill="url(#tower)" opacity="{.45 + depth * .5:.2f}"/>'
                   f'<rect x="{x:.0f}" y="{base - ht:.0f}" width="{tw:.0f}" height="3" fill="{top}"/></g>')
bdefs = (fade("tower", 0, 0, 0, 1, [(0, "#3A6BC9", 1), (.5, "#14306B", 1), (1, BG, 1)])
         + '<radialGradient id="bglow" cx=".5" cy="1" r=".8"><stop offset="0" stop-color="#1E4FA8" stop-opacity=".55"/>'
         + f'<stop offset="1" stop-color="{DEEP}" stop-opacity="0"/></radialGradient>')
bcss = (".tw2{transform-box:fill-box;transform-origin:bottom;animation:tw2 7s ease-in-out infinite alternate}"
        "@keyframes tw2{to{transform:scaleY(1.18)}}"
        f".ps{{font:900 22px {MONO};fill:url(#chrome);letter-spacing:6px}}.pt{{font:700 12px {MONO};fill:{MUTED};letter-spacing:3px}}"
        ".bl{animation:bl 1.2s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
        "@media (prefers-reduced-motion:reduce){.tw2,.bl{animation:none}}")
bbody = (f'<rect width="1000" height="240" rx="12" fill="{DEEP}"/><rect width="1000" height="240" rx="12" fill="url(#bglow)"/>'
         f'<clipPath id="bc"><rect width="1000" height="240" rx="12"/></clipPath><g clip-path="url(#bc)">{towers}'
         f'<rect width="1000" height="240" fill="url(#scan)"/></g>'
         '<text x="500" y="56" text-anchor="middle" class="ps">03S9 SYSTEM</text>'
         '<text x="500" y="80" text-anchor="middle" class="pt">DATA · BACKEND · AI — VERSION 2026</text>'
         '<g class="bl"><text x="500" y="226" text-anchor="middle" class="pt">▶ PRESS START</text></g>')
(A / "boot.svg").write_text(scene(1000, 240, "Tela de boot: torres azuis iluminadas por baixo, 03S9 SYSTEM e PRESS START piscando", bcss, bbody, bdefs))

# ---- botões 88x31 da web antiga ----
BTNS = [("PYTHON", "POWERED"), ("RUST", "INSIDE"), ("SQL", "4 LIFE"), ("CLAUDE", "CODE"), ("Y2K", "READY"),
        ("NAVY", "MODE"), ("HTML", "IS ART"), ("03S9", "★ ★ ★"), ("OPEN", "SOURCE"), ("VIEW IN", "ANY BROWSER")]
wb = ""
for k, (a, b) in enumerate(BTNS):
    x = 9 + k * 99
    face = ["url(#tbar)", SURFACE, "url(#tbar)", BG][k % 4]
    wb += (f'<g class="w8" style="animation-delay:{-k * .7:.1f}s"><rect x="{x}" y="14" width="88" height="31" fill="{face}" stroke="{LINE}" stroke-width="1"/>'
           f'<path d="M{x} 45V14H{x + 88}" fill="none" stroke="#9DB6E8" stroke-width="1.2"/><path d="M{x + 88} 14V45H{x}" fill="none" stroke="{SHADOW}" stroke-width="1.2"/>'
           f'<rect x="{x + 2}" y="16" width="84" height="12" fill="#FFFFFF" fill-opacity=".1"/>'
           f'<text x="{x + 44}" y="27" text-anchor="middle" class="b1">{escape(a)}</text>'
           f'<text x="{x + 44}" y="40" text-anchor="middle" class="b2">{escape(b)}</text></g>')
wcss = (f".b1{{font:900 9px {MONO};fill:{B}}}.b2{{font:700 8px {MONO};fill:{P}}}"
        ".w8{animation:w8 4s ease-in-out infinite}@keyframes w8{50%{transform:translateY(-2px)}}"
        "@media (prefers-reduced-motion:reduce){.w8{animation:none}}")
(A / "webbuttons.svg").write_text(scene(1000, 60, "Botões 88x31 da web antiga: Python powered, Rust inside, SQL 4 life, Claude Code, Y2K ready", wcss, wb))


def button(name, w, face, stroke, ink):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w + 6}" height="52" viewBox="0 0 {w + 6} 52" role="img" aria-label="{name}"><title>{name}</title>'
            f'<rect x="6" y="6" width="{w}" height="40" rx="20" fill="{SHADOW}"/>'
            f'<rect x="1" y="1" width="{w - 2}" height="38" rx="19" fill="{face}" stroke="{stroke}" stroke-width="2"/>'
            f'<rect x="8" y="4" width="{w - 16}" height="15" rx="7.5" fill="#FFFFFF" fill-opacity=".22"/>'
            f'<text x="{w / 2}" y="26" text-anchor="middle" font-family="{MONO}" font-weight="700" font-size="15" letter-spacing="1.5" fill="{ink}">{name}</text></svg>\n')


(A / "btn-linkedin.svg").write_text(button("LINKEDIN", 128, P, P, BG))
(A / "btn-github.svg").write_text(button("GITHUB", 106, SURFACE, LINE, B))
print("ok cards")
