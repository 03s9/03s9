"""Embute as fontes do perfil (base64) nos SVGs: GitHub serve SVG via <img>, que não baixa webfonts.

Família 'S9': peso <800 = JetBrains Mono (mesmo avanço 0.6em do Courier, layouts intactos);
peso >=800 = Space Grotesk (títulos). Idempotente.

Uso: python3 scripts/fonts.py arquivo.svg [...]
"""
import base64, pathlib, re, sys

FONTS = pathlib.Path(__file__).resolve().parent.parent / "assets/fonts"
MARK = "font-family:'S9'"
OLD = re.compile(r"'Courier New',\s*ui-monospace,\s*monospace")
NEW = "'S9',ui-monospace,monospace"


def _face(file: str, weights: str) -> str:
    b64 = base64.b64encode((FONTS / file).read_bytes()).decode()
    return f"@font-face{{{MARK};font-weight:{weights};src:url(data:font/woff2;base64,{b64}) format('woff2')}}"


def embed(svg: str) -> str:
    svg = OLD.sub(NEW, svg)
    if MARK in svg or "<text" not in svg:
        return svg
    css = _face("jetbrains-mono-700.woff2", "100 799") + _face("space-grotesk-700.woff2", "800 1000")
    return re.sub(r"(<svg\b[^>]*>)", lambda m: m.group(1) + f"<style>{css}</style>", svg, count=1)


if __name__ == "__main__":
    for p in map(pathlib.Path, sys.argv[1:]):
        p.write_text(embed(p.read_text(encoding="utf-8")), encoding="utf-8")
