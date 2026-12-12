#!/usr/bin/env python3
"""Monta as folhas de apresentação (PNG) a partir dos SVGs:
  - folha-do-elenco.png        (os 7 personagens lado a lado)
  - gilberto/folha-gilberto.png (corpo inteiro + variações do busto)
Usa o Google Chrome em modo headless.  Uso: python3 montar_folhas.py
"""
import re
import subprocess
import tempfile
from pathlib import Path

AQUI = Path(__file__).parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """body{margin:0;font-family:-apple-system,Helvetica,Arial,sans-serif;background:#F4F5F7;color:#1E1E24}
h1{margin:0;padding:28px 36px 0;font-size:30px;letter-spacing:.5px} p{margin:4px 36px 0;color:#666;font-size:15px}
.row{display:flex;gap:14px;padding:22px 30px 30px} .c{background:#fff;border-radius:16px;padding:14px 10px;
display:flex;flex-direction:column;align-items:center;box-shadow:0 2px 8px #0001}
b{font-size:20px;margin-top:6px} span{font-size:13px;color:#666;margin-top:2px}
.g{display:grid;grid-template-columns:repeat(3,1fr);gap:14px} .g b{font-size:15px}"""

ELENCO = [("01-gilberto", "Gilberto", "31 · Apresentador"), ("02-pedro", "Pedro", "32 · Mecânico"),
          ("03-vinicius", "Vinicius", "31 · Vendedor"), ("04-ricardo", "Ricardo", "46 · Cliente cético"),
          ("05-lucas", "Lucas", "26 · Cliente jovem"), ("06-fernanda", "Fernanda", "38 · Cliente mãe"),
          ("07-juliana", "Juliana", "29 · Cliente arquiteta")]

VARIACOES = [("busto-sorriso", "Sorriso (padrão)"), ("busto-boca-fechada", "Boca fechada · M / B / P"),
             ("busto-boca-aberta", "Boca aberta · A / E / I"), ("busto-boca-o", "Boca “O” · O / U"),
             ("busto-piscando", "Piscando")]


def embutir(arquivo, largura, altura, sufixo):
    """Lê um SVG, ajusta o tamanho e torna os ids únicos (vários SVGs na mesma página)."""
    s = (AQUI / arquivo).read_text(encoding="utf-8")
    s = re.sub(r'width="\d+" height="\d+"', f'width="{largura}" height="{altura}"', s, count=1)
    return re.sub(r'(id="|url\(#)([A-Za-z0-9-]+)', lambda m: m.group(1) + m.group(2) + "-" + sufixo, s)


def foto(html, saida, w, h):
    with tempfile.TemporaryDirectory() as tmp:
        pagina = Path(tmp) / "folha.html"
        pagina.write_text(html, encoding="utf-8")
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h}",
                        "--force-device-scale-factor=2", f"--screenshot={AQUI / saida}", pagina.as_uri()],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("ok", saida)


def folha_elenco():
    cards = []
    for i, (arq, nome, desc) in enumerate(ELENCO):
        cards.append(f'<div class="c">{embutir(arq + ".svg", 200, 480, str(i))}<b>{nome}</b><span>{desc}</span></div>')
    html = (f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
            f'<h1>ELENCO 2D — Fábrica de Vídeos OMODA &amp; JAECOO</h1><p>Equipe fixa · Clientes</p>'
            f'<div class="row">{"".join(cards)}</div></body></html>')
    foto(html, "folha-do-elenco.png", 1690, 690)


def folha_gilberto():
    cards = []
    for i, (arq, nome) in enumerate(VARIACOES):
        cards.append(f'<div class="c">{embutir("gilberto/" + arq + ".svg", 230, 302, "v" + str(i))}<b>{nome}</b></div>')
    corpo = embutir("01-gilberto.svg", 250, 600, "corpo")
    html = (f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
            f'<h1>GILBERTO — apresentador</h1><p>Corpo inteiro + busto para vídeos (bocas para dublagem e piscada)</p>'
            f'<div class="row"><div class="c">{corpo}<b>Corpo inteiro</b></div>'
            f'<div class="g">{"".join(cards)}</div></div></body></html>')
    foto(html, "gilberto/folha-gilberto.png", 1110, 900)


if __name__ == "__main__":
    folha_elenco()
    folha_gilberto()
