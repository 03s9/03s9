"""Paleta navy 60/30/10 (amostrada das imagens do perfil). Todo gerador importa daqui, por papel."""
import base64, pathlib

BG = "#040C24"       # 60%: fundo das cenas
SURFACE = "#0B1D4A"  # 30%: face dos cards, pílulas
ACCENT = "#6FA8FF"   # 10%: barras, cursor, destaques
INK = "#E6EEFF"      # texto principal
MUTED = "#A9BCE0"    # texto secundário, estrelas
LINE = "#1E3F8F"     # bordas e trilhos
SHADOW = "#01061A"   # sombra dos cards
DEEP = "#020818"     # topo dos gradientes de céu/mar

IMG = pathlib.Path(__file__).resolve().parent.parent / "assets/img"


def img64(name: str) -> str:
    """data URI de assets/img/<name>.jpg (SVG em <img> não carrega arquivo externo)."""
    return "data:image/jpeg;base64," + base64.b64encode((IMG / f"{name}.jpg").read_bytes()).decode()
