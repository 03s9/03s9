"""Embute as fontes do perfil (base64) nos SVGs: GitHub serve SVG via <img>, que não baixa webfonts.

Família 'S9': peso <600 = JetBrains Mono Regular, 600-799 = JetBrains Mono Bold (mesmo avanço 0.6em do
Courier, layouts intactos), >=800 = Silkscreen (títulos pixel, estética PS1/Y2K). Idempotente: re-embute trocando o bloco anterior.

Uso: python3 scripts/fonts.py arquivo.svg [...]
"""
import base64, pathlib, re, sys

FONTS = pathlib.Path(__file__).resolve().parent.parent / "assets/fonts"
MARK = "font-family:'S9'"
BLOCK = re.compile(r"<style>@font-face\{font-family:'S9'.*?</style>", re.S)
OLD = re.compile(r"'Courier New',\s*ui-monospace,\s*monospace")
NEW = "'S9',ui-monospace,monospace"


def _face(file: str, weights: str) -> str:
    b64 = base64.b64encode((FONTS / file).read_bytes()).decode()
    return f"@font-face{{{MARK};font-weight:{weights};src:url(data:font/woff2;base64,{b64}) format('woff2')}}"


def embed(svg: str) -> str:
    svg = BLOCK.sub("", OLD.sub(NEW, svg))
    if "<text" not in svg:
        return svg
    css = (_face("jetbrains-mono-400.woff2", "100 599") + _face("jetbrains-mono-700.woff2", "600 799")
           + _face("silkscreen-700.woff2", "800 1000"))
    return re.sub(r"(<svg\b[^>]*>)", lambda m: m.group(1) + f"<style>{css}</style>", svg, count=1)


if __name__ == "__main__":
    for p in map(pathlib.Path, sys.argv[1:]):
        p.write_text(embed(p.read_text(encoding="utf-8")), encoding="utf-8")
