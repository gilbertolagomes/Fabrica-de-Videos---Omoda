#!/usr/bin/env python3
"""Gera os personagens 2D (SVG, estilo flat com contorno) da Fábrica de Vídeos.

Uso:  python3 gerar_personagens.py
Saída: um SVG por personagem nesta mesma pasta.

Todos usam o mesmo "esqueleto" (cabeça, tronco, braços, pernas) para que o
elenco tenha proporções e traço consistentes. Cada personagem muda cores,
cabelo, barba, roupas e acessórios.
"""
from pathlib import Path

OUT = Path(__file__).parent
INK = "#26262B"          # cor do contorno
SW = 4                    # espessura do contorno
CX = 200                  # centro horizontal
HEAD_Y = 190              # centro da cabeça


# ---------------------------------------------------------------- utilidades
def limb(points, width, color):
    """Membro com contorno: traço escuro largo + traço colorido por cima."""
    d = "M" + " L".join(f"{x},{y}" for x, y in points)
    return (
        f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{width + 2 * SW}" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
    )


def shape(d, fill, stroke=True, extra=""):
    s = f' stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{s} {extra}/>'


def darker(hex_color, f=0.82):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r * f), int(g * f), int(b * f))


# ---------------------------------------------------------------- corpo base
def body(c):
    """Pernas, sapatos, tronco, braços e mãos."""
    p = []
    sw, ww, hw = c["shoulder"], c["waist"], c["hip"]
    skin = c["skin"]

    # pernas
    leg_w = c.get("leg_w", 54)
    for s in (-1, 1):
        p.append(limb([(CX + s * 30, 600), (CX + s * 36, 895)], leg_w, c["pants"]))
    # sapatos
    for s in (-1, 1):
        x = CX + s * 44
        p.append(shape(f"M{x - 34},918 Q{x - 34},892 {x - 10},890 L{x + 14},890 "
                       f"Q{x + 38},894 {x + 38},918 Z", c["shoes"]))
        if c.get("shoe_sole"):
            p.append(f'<rect x="{x - 34}" y="912" width="72" height="8" rx="4" '
                     f'fill="{c["shoe_sole"]}" stroke="{INK}" stroke-width="{SW}"/>')
    # quadril (cobre o topo das pernas)
    p.append(f'<path d="M{CX - hw},560 L{CX + hw},560 L{CX + hw + 4},648 '
             f'L{CX - hw - 4},648 Z" fill="{c["pants"]}"/>')
    p.append(f'<path d="M{CX - hw},560 L{CX - hw - 4},648 M{CX + hw},560 L{CX + hw + 4},648" '
             f'stroke="{INK}" stroke-width="{SW}" fill="none"/>')
    p.append(f'<path d="M{CX},590 L{CX},648" stroke="{darker(c["pants"], .7)}" stroke-width="3"/>')

    # pescoço
    p.append(f'<rect x="{CX - 20}" y="250" width="40" height="70" fill="{skin}" '
             f'stroke="{INK}" stroke-width="{SW}"/>')
    p.append(f'<rect x="{CX - 18}" y="262" width="36" height="14" fill="{darker(skin, .85)}"/>')

    # tronco (camisa / camiseta)
    top = c.get("torso_bottom", 580)
    torso = (f"M{CX - sw},340 Q{CX - sw},300 {CX - sw + 40},298 L{CX + sw - 40},298 "
             f"Q{CX + sw},300 {CX + sw},340 L{CX + ww},{top} L{CX - ww},{top} Z")
    p.append(shape(torso, c["shirt"]))
    return p, torso


def arms(c, left=None, right=None):
    """Braços. left/right = lista de pontos (ombro→cotovelo→mão)."""
    sw = c["shoulder"]
    left = left or [(CX - sw + 22, 330), (CX - sw - 10, 450), (CX - sw - 4, 560)]
    right = right or [(CX + sw - 22, 330), (CX + sw + 10, 450), (CX + sw + 4, 560)]
    p = []
    sleeve = c.get("sleeve", "short")
    for pts in (left, right):
        p.append(limb(pts, 40, c["skin"]))
        if sleeve == "short":
            p.append(limb(pts[:1] + [((pts[0][0] * 2 + pts[1][0]) / 3,
                                      (pts[0][1] * 2 + pts[1][1]) / 3)], 46, c["sleeve_color"]))
        elif sleeve == "long":
            p.append(limb(pts[:2] + [((pts[1][0] * 2 + pts[2][0]) / 3,
                                      (pts[1][1] * 2 + pts[2][1]) / 3)], 46, c["sleeve_color"]))
        elif sleeve == "full":
            p.append(limb(pts[:2] + [((pts[1][0] + pts[2][0] * 3) / 4,
                                      (pts[1][1] + pts[2][1] * 3) / 4)], 46, c["sleeve_color"]))
        hx, hy = pts[-1]
        p.append(f'<circle cx="{hx}" cy="{hy}" r="21" fill="{c["skin"]}" stroke="{INK}" '
                 f'stroke-width="{SW}"/>')
    return p


# ---------------------------------------------------------------- cabeça
def head(c):
    p = []
    rx, ry = c.get("head_rx", 78), c.get("head_ry", 86)
    skin = c["skin"]
    for s in (-1, 1):  # orelhas
        p.append(f'<ellipse cx="{CX + s * rx}" cy="{HEAD_Y + 12}" rx="14" ry="20" '
                 f'fill="{skin}" stroke="{INK}" stroke-width="{SW}"/>')
    if c.get("head_path"):
        p.append(shape(c["head_path"], skin))
    else:
        p.append(f'<ellipse cx="{CX}" cy="{HEAD_Y}" rx="{rx}" ry="{ry}" fill="{skin}" '
                 f'stroke="{INK}" stroke-width="{SW}"/>')
    return p


def eyes(c):
    p = []
    ey = HEAD_Y + 12
    for s in (-1, 1):
        x = CX + s * 30
        if c.get("squint"):
            p.append(f'<ellipse cx="{x}" cy="{ey}" rx="12" ry="8" fill="#FFFFFF" '
                     f'stroke="{INK}" stroke-width="3"/>')
            p.append(f'<circle cx="{x}" cy="{ey}" r="6.5" fill="{c["eye"]}"/>')
            p.append(f'<circle cx="{x}" cy="{ey}" r="3" fill="#111"/>')
            # pálpebra inferior "sorrindo"
            p.append(f'<path d="M{x - 13},{ey + 6} Q{x},{ey + 1} {x + 13},{ey + 6} L{x + 13},{ey + 10} '
                     f'L{x - 13},{ey + 10} Z" fill="{c["skin"]}"/>')
            p.append(f'<path d="M{x - 13},{ey + 6} Q{x},{ey + 1} {x + 13},{ey + 6}" '
                     f'stroke="{INK}" stroke-width="2.5" fill="none"/>')
        else:
            p.append(f'<ellipse cx="{x}" cy="{ey}" rx="12" ry="11" fill="#FFFFFF" '
                     f'stroke="{INK}" stroke-width="3"/>')
            p.append(f'<circle cx="{x}" cy="{ey + 1}" r="7" fill="{c["eye"]}"/>')
            p.append(f'<circle cx="{x}" cy="{ey + 1}" r="3.2" fill="#111"/>')
        p.append(f'<circle cx="{x + 2.5}" cy="{ey - 2}" r="2" fill="#FFFFFF"/>')
    return p


def brows(c):
    p = []
    by = HEAD_Y - 10
    t = c.get("brow_w", 6)
    raise_l, raise_r = c.get("brow_raise", (0, 0))
    for s, r in ((-1, raise_l), (1, raise_r)):
        x0, x1 = CX + s * 14, CX + s * 46
        p.append(f'<path d="M{x0},{by + 2 - r} Q{(x0 + x1) / 2},{by - 6 - r} {x1},{by + 2 - r * .6}" '
                 f'stroke="{c["brow"]}" stroke-width="{t}" stroke-linecap="round" fill="none"/>')
    if c.get("brow_scar"):  # falha na sobrancelha esquerda (do personagem = lado direito da tela? não: esquerda da tela)
        p.append(f'<path d="M{CX - 34},{by - 10} L{CX - 28},{by + 6}" stroke="{c["skin"]}" '
                 f'stroke-width="4" stroke-linecap="round"/>')
        p.append(f'<path d="M{CX - 36},{by - 12} L{CX - 30},{by + 8}" stroke="{darker(c["skin"], .75)}" '
                 f'stroke-width="1.6" stroke-linecap="round"/>')
    return p


def nose_mouth(c):
    p = []
    p.append(f'<path d="M{CX - 2},{HEAD_Y + 24} Q{CX - 12},{HEAD_Y + 46} {CX},{HEAD_Y + 48} '
             f'Q{CX + 10},{HEAD_Y + 48} {CX + 8},{HEAD_Y + 40}" stroke="{INK}" stroke-width="3" '
             f'fill="none" stroke-linecap="round"/>')
    my = HEAD_Y + 64
    m = c.get("mouth", "smile")
    lip = c.get("lip", "#8C2F2F")
    if m == "big":
        p.append(shape(f"M{CX - 30},{my} Q{CX},{my + 38} {CX + 30},{my} Q{CX},{my + 8} {CX - 30},{my} Z", "#7A2626"))
        p.append(f'<path d="M{CX - 25},{my + 3} Q{CX},{my + 10} {CX + 25},{my + 3} L{CX + 22},{my + 11} '
                 f'Q{CX},{my + 17} {CX - 22},{my + 11} Z" fill="#FFFFFF"/>')
    elif m == "smile":
        p.append(f'<path d="M{CX - 22},{my} Q{CX},{my + 20} {CX + 22},{my}" stroke="{INK}" '
                 f'stroke-width="4" fill="none" stroke-linecap="round"/>')
    elif m == "smirk":
        p.append(f'<path d="M{CX - 18},{my + 6} Q{CX + 4},{my + 12} {CX + 22},{my - 2}" stroke="{INK}" '
                 f'stroke-width="4" fill="none" stroke-linecap="round"/>')
    elif m == "flat":
        p.append(f'<path d="M{CX - 18},{my + 6} Q{CX},{my + 4} {CX + 18},{my + 8}" stroke="{INK}" '
                 f'stroke-width="4" fill="none" stroke-linecap="round"/>')
    elif m == "lips":
        p.append(f'<path d="M{CX - 20},{my + 2} Q{CX},{my + 20} {CX + 20},{my + 2} Q{CX},{my + 6} {CX - 20},{my + 2} Z" '
                 f'fill="{lip}" stroke="{INK}" stroke-width="2.5"/>')
    if c.get("blush"):
        for s in (-1, 1):
            p.append(f'<ellipse cx="{CX + s * 46}" cy="{HEAD_Y + 44}" rx="13" ry="7" '
                     f'fill="{c["blush"]}" opacity=".45"/>')
    return p


def jaw_beard(cid, rx, ry, a0, a1, inset, width, color, opacity=1):
    """Barba que acompanha a mandíbula: arco grosso preso (clip) ao contorno do rosto.
    a0/a1 = ângulos (graus) do início/fim do arco; 90° = queixo."""
    import math
    r_x, r_y = rx - inset, ry - inset
    x0, y0 = CX + r_x * math.cos(math.radians(a0)), HEAD_Y + r_y * math.sin(math.radians(a0))
    x1, y1 = CX + r_x * math.cos(math.radians(a1)), HEAD_Y + r_y * math.sin(math.radians(a1))
    return (f'<clipPath id="{cid}"><ellipse cx="{CX}" cy="{HEAD_Y}" rx="{rx - 2}" ry="{ry - 2}"/></clipPath>'
            f'<path d="M{x0:.1f},{y0:.1f} A{r_x},{r_y} 0 0 0 {x1:.1f},{y1:.1f}" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linecap="round" clip-path="url(#{cid})" opacity="{opacity}"/>')


def svg(name, layers, bg=None):
    body_ = "\n  ".join(layers)
    bg_ = f'<rect width="400" height="960" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 960" width="400" height="960">\n'
            f'  <title>{name}</title>\n  {bg_}\n  {body_}\n</svg>\n')


def badge(x, y, color="#1E1E24", label=None):
    """Selo genérico no peito (troque pelo logo oficial na edição)."""
    s = (f'<rect x="{x - 14}" y="{y - 10}" width="28" height="20" rx="5" fill="{color}" '
         f'stroke="{INK}" stroke-width="2.5"/>')
    if label:
        s += (f'<text x="{x}" y="{y + 4}" font-family="Arial, sans-serif" font-size="9" '
              f'font-weight="700" fill="#FFF" text-anchor="middle">{label}</text>')
    return s


def cabeca_gilberto(skin):
    """Rosto do Gilberto desenhado sob medida a partir da foto de referência:
    rosto largo, cabelo curto penteado de lado, sobrancelhas grossas e retas,
    nariz largo, bigode cheio, barba no contorno da mandíbula e queixo cheio."""
    hair, beard, dark = "#17130F", "#1B1714", darker(skin, .86)
    k = []
    # orelhas
    for x in (121, 279):
        k.append(f'<ellipse cx="{x}" cy="206" rx="13" ry="21" fill="{skin}" stroke="{INK}" stroke-width="{SW}"/>')
        k.append(f'<path d="M{x + (4 if x < 200 else -4)},198 q{-5 if x < 200 else 5},8 0,16" stroke="{dark}" stroke-width="3" fill="none"/>')
    # rosto: largo nas maçãs, mandíbula arredondada
    rosto = "M122,182 Q120,102 200,98 Q280,102 278,182 Q280,238 262,264 Q236,294 200,296 Q164,294 138,264 Q120,238 122,182 Z"
    k.append(f'<path d="{rosto}" fill="{skin}" stroke="{INK}" stroke-width="{SW}"/>')
    # bochechas: barba rala (sombra suave) e leve rubor
    k.append(f'<clipPath id="gil-rosto"><path d="{rosto}"/></clipPath>')
    k.append(f'<g clip-path="url(#gil-rosto)"><path d="M118,214 Q126,262 160,276 L240,276 Q274,262 282,214 '
             f'L282,300 L118,300 Z" fill="{beard}" opacity=".12"/></g>')
    for x in (152, 248):
        k.append(f'<ellipse cx="{x}" cy="236" rx="14" ry="8" fill="#E8866A" opacity=".35"/>')
    # barba: costeletas → mandíbula → queixo cheio (passa um pouco do contorno, dá volume)
    barba = ("M122,206 Q121,258 144,280 Q168,308 200,310 Q232,308 256,280 Q279,258 278,206 "
             "L270,208 Q268,248 252,262 Q242,270 236,272 Q228,290 214,292 Q200,288 186,292 "
             "Q172,290 164,272 Q158,270 148,262 Q132,248 130,208 Z")
    k.append(f'<path d="{barba}" fill="{beard}"/>')
    k.append(f'<path d="M122,206 Q121,258 144,280 Q168,308 200,310 Q232,308 256,280 Q279,258 278,206" '
             f'fill="none" stroke="{INK}" stroke-width="{SW}"/>')
    # linhas do sorriso
    k.append(f'<path d="M166,232 Q156,246 160,260 M234,232 Q244,246 240,260" stroke="{dark}" stroke-width="3" '
             f'fill="none" stroke-linecap="round"/>')
    # boca aberta sorrindo (dentes de cima aparecendo)
    k.append(f'<path d="M166,263 Q200,304 234,263 Q200,272 166,263 Z" fill="#7A2626" stroke="{INK}" stroke-width="3"/>')
    k.append(f'<path d="M171,265 Q200,273 229,265 L226,276 Q200,283 174,276 Z" fill="#FFFFFF"/>')
    # bigode cheio, ligado à barba nos cantos da boca
    k.append(f'<path d="M160,262 Q172,246 200,250 Q228,246 240,262 Q222,257 200,259 '
             f'Q178,257 160,262 Z" fill="{beard}" stroke="{INK}" stroke-width="2.5"/>')
    k.append(f'<path d="M161,263 L160,274 M239,263 L240,274" stroke="{beard}" stroke-width="6" stroke-linecap="round"/>')
    # nariz largo
    k.append(f'<path d="M198,204 Q195,222 190,234" stroke="{dark}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    k.append(f'<path d="M186,236 Q176,246 188,251 Q200,256 212,251 Q224,246 214,236" stroke="{INK}" stroke-width="3" '
             f'fill="none" stroke-linecap="round"/>')
    for x in (193, 207):
        k.append(f'<ellipse cx="{x}" cy="248" rx="3.5" ry="2.2" fill="#5A3020"/>')
    # olhos sorrindo (amendoados)
    for i, x in enumerate((170, 230)):
        olho = f"M{x - 14},196 Q{x},184 {x + 14},195 Q{x},203 {x - 14},196 Z"
        k.append(f'<clipPath id="gil-olho{i}"><path d="{olho}"/></clipPath>')
        k.append(f'<path d="{olho}" fill="#FFFFFF"/>')
        k.append(f'<g clip-path="url(#gil-olho{i})"><circle cx="{x}" cy="194" r="7.5" fill="#3B2416"/>'
                 f'<circle cx="{x}" cy="194" r="3.5" fill="#111"/><circle cx="{x + 2.5}" cy="191.5" r="2" fill="#FFF"/></g>')
        k.append(f'<path d="M{x - 15},197 Q{x},182 {x + 15},195" stroke="{INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>')
        k.append(f'<path d="M{x - 11},200 Q{x},205 {x + 11},199" stroke="{dark}" stroke-width="2.5" fill="none" stroke-linecap="round"/>')
    # sobrancelhas grossas, quase retas
    k.append(f'<path d="M148,176 Q166,165 190,170 L189,179 Q168,175 150,184 Z" fill="{hair}"/>')
    k.append(f'<path d="M252,176 Q234,165 210,170 L211,179 Q232,175 250,184 Z" fill="{hair}"/>')
    # cabelo: laterais curtas (degradê) + topo curto penteado de lado
    for pts in ("M122,184 Q118,132 140,118 L136,184 Z", "M278,184 Q282,132 260,118 L264,184 Z"):
        k.append(f'<path d="{pts}" fill="#3A322C"/>')
    k.append(f'<path d="M122,184 L131,184 L131,212 L123,210 Z M278,184 L269,184 L269,212 L277,210 Z" fill="{beard}"/>')
    k.append(f'<path d="M124,170 Q110,96 196,86 Q286,84 277,172 Q274,148 262,136 Q240,120 204,122 '
             f'Q176,122 156,126 Q138,134 132,150 Q128,160 124,170 Z" fill="{hair}" stroke="{INK}" stroke-width="{SW}"/>')
    k.append(f'<path d="M148,112 Q188,94 244,104 M162,124 Q200,108 252,118 M140,132 Q150,116 172,110" '
             f'stroke="#40372F" stroke-width="3" fill="none" stroke-linecap="round"/>')
    return k


# =================================================================== ELENCO
def gilberto():
    c = dict(skin="#E0AA84", shirt="#F7F7F3", sleeve_color="#F7F7F3", pants="#2F3D5C",
             shoes="#FFFFFF", shoe_sole="#D9D9D9", shoulder=112, waist=100, hip=74,
             eye="#3B2416", brow="#17130F", brow_w=9, squint=True, mouth="big",
             head_rx=84, head_ry=86, blush="#E48C70")
    p, _ = body(c)
    # gola polo + carcela + botões
    p.append(shape(f"M{CX - 34},298 L{CX - 2},336 L{CX - 22},350 L{CX - 46},306 Z", "#FFFFFF"))
    p.append(shape(f"M{CX + 34},298 L{CX + 2},336 L{CX + 22},350 L{CX + 46},306 Z", "#FFFFFF"))
    p.append(f'<path d="M{CX},336 L{CX},392" stroke="{INK}" stroke-width="3"/>')
    for y in (352, 374):
        p.append(f'<circle cx="{CX + 6}" cy="{y}" r="3" fill="#BBB"/>')
    p.append(badge(CX + 58, 360, "#1E1E24"))
    # correntinha
    p.append(f'<path d="M{CX - 18},300 Q{CX},330 {CX + 18},300" stroke="#D4A62A" stroke-width="3" fill="none"/>')
    p.append(f'<path d="M{CX - 108},578 L{CX + 108},578" stroke="#2A2A2A" stroke-width="10"/>')
    p += arms(c)
    p += cabeca_gilberto(c["skin"])
    return svg("Gilberto — apresentador", p)


def pedro():
    c = dict(skin="#C48A62", shirt="#232326", sleeve_color="#232326", pants="#4B5059",
             shoes="#2B2622", shoe_sole="#141414", shoulder=102, waist=86, hip=68, leg_w=50,
             eye="#2E1B10", brow="#1E1612", brow_w=6, mouth="big", squint=True,
             head_rx=70, head_ry=90, blush="#D98068")
    p, _ = body(c)
    # macacão: parte de baixo + mangas amarradas na cintura
    p.append(f'<path d="M{CX - 96},560 L{CX + 96},560 L{CX + 96},600 L{CX - 96},600 Z" fill="#4B5059" '
             f'stroke="{INK}" stroke-width="{SW}"/>')
    p.append(shape(f"M{CX - 10},566 Q{CX - 60},598 {CX - 80},690 L{CX - 56},694 Q{CX - 40},620 {CX},590 Z", "#565C66"))
    p.append(shape(f"M{CX + 10},566 Q{CX + 60},598 {CX + 72},686 L{CX + 50},692 Q{CX + 38},620 {CX},590 Z", "#565C66"))
    p.append(f'<circle cx="{CX}" cy="580" r="15" fill="#565C66" stroke="{INK}" stroke-width="{SW}"/>')
    # pano vermelho no bolso
    p.append(shape(f"M{CX + 76},600 L{CX + 100},604 L{CX + 104},668 Q{CX + 92},660 {CX + 84},672 Z", "#C8322B"))
    # gola da camiseta
    p.append(f'<path d="M{CX - 26},300 Q{CX},322 {CX + 26},300" stroke="{INK}" stroke-width="{SW}" fill="none"/>')
    # braço direito segurando chave inglesa
    p += arms(c, right=[(CX + 88, 330), (CX + 128, 430), (CX + 118, 520)])
    p.append(f'<g transform="rotate(-28 {CX + 118} 520)">'
             f'<rect x="{CX + 110}" y="430" width="16" height="96" rx="6" fill="#B9C0C8" stroke="{INK}" stroke-width="{SW}"/>'
             f'<path d="M{CX + 100},404 Q{CX + 118},390 {CX + 136},404 L{CX + 130},434 L{CX + 106},434 Z M{CX + 112},404 L{CX + 124},404 L{CX + 124},418 L{CX + 112},418 Z" '
             f'fill="#B9C0C8" fill-rule="evenodd" stroke="{INK}" stroke-width="{SW}"/></g>')
    p.append(f'<circle cx="{CX + 118}" cy="520" r="21" fill="{c["skin"]}" stroke="{INK}" stroke-width="{SW}"/>')
    # graxa no antebraço
    p.append(f'<ellipse cx="{CX - 112}" cy="500" rx="9" ry="4" fill="#2B2B2B" opacity=".35"/>')
    inicio_cabeca = len(p)
    p += head(c)
    beard = "#1E1612"
    # barba fina: contorno da mandíbula (chin strap) + cavanhaque fino
    p.append(jaw_beard("pedro-mandibula", 70, 90, 150, 30, 5, 9, beard, .9))
    p.append(f'<clipPath id="pedro-queixo"><ellipse cx="{CX}" cy="{HEAD_Y}" rx="68" ry="88"/></clipPath>'
             f'<path d="M{CX - 16},{HEAD_Y + 100} L{CX - 14},{HEAD_Y + 80} Q{CX},{HEAD_Y + 86} {CX + 14},{HEAD_Y + 80} '
             f'L{CX + 16},{HEAD_Y + 100} Z" fill="{beard}" clip-path="url(#pedro-queixo)"/>')
    p += nose_mouth(c)
    # bigode fino e ralo
    p.append(f'<path d="M{CX - 28},{HEAD_Y + 62} Q{CX},{HEAD_Y + 52} {CX + 28},{HEAD_Y + 62}" stroke="{beard}" '
             f'stroke-width="5" opacity=".75" fill="none" stroke-linecap="round"/>')
    p += eyes(c)
    p += brows(c)
    # cabelo: laterais curtas + topete volumoso penteado para cima e para trás
    for s in (-1, 1):
        p.append(f'<path d="M{CX + s * 70},186 Q{CX + s * 74},140 {CX + s * 56},116 L{CX + s * 58},186 Z" fill="#3A2C24"/>')
    p.append(shape(f"M{CX - 68},160 Q{CX - 78},96 {CX - 36},78 Q{CX + 4},62 {CX + 44},72 "
                   f"Q{CX + 76},86 {CX + 70},160 L{CX + 62},160 Q{CX + 56},118 {CX + 36},110 "
                   f"Q{CX + 6},104 {CX - 20},114 Q{CX - 48},124 {CX - 60},160 Z", "#1E1612"))
    p.append(f'<path d="M{CX - 50},112 Q{CX - 34},84 {CX + 4},76 M{CX - 24},112 Q{CX - 8},88 {CX + 30},80 '
             f'M{CX + 6},110 Q{CX + 22},92 {CX + 52},92" stroke="#43352C" stroke-width="3" fill="none" stroke-linecap="round"/>')
    # cabeça um pouco menor, escalada a partir do pescoço
    p[inicio_cabeca:] = [f'<g transform="translate({CX} 268) scale(.85) translate({-CX} -268)">' + "".join(p[inicio_cabeca:]) + "</g>"]
    return svg("Pedro — mecânico", p)


def vinicius():
    c = dict(skin="#EEC3A0", shirt="#A9CBEA", sleeve_color="#A9CBEA", sleeve="long",
             pants="#1F2A46", shoes="#6B4226", shoulder=100, waist=86, hip=66, leg_w=50,
             eye="#6D8F7E", brow="#6B4A2E", brow_w=6, mouth="smirk", head_rx=74, head_ry=90,
             blush="#E79C86")
    p, _ = body(c)
    # gola social + botões + bolso com crachá
    p.append(shape(f"M{CX - 30},298 L{CX - 4},330 L{CX - 18},344 L{CX - 40},304 Z", "#C3DDF3"))
    p.append(shape(f"M{CX + 30},298 L{CX + 4},330 L{CX + 18},344 L{CX + 40},304 Z", "#C3DDF3"))
    p.append(f'<path d="M{CX},330 L{CX},576" stroke="{darker("#A9CBEA", .8)}" stroke-width="3"/>')
    for y in (360, 410, 460, 510):
        p.append(f'<circle cx="{CX + 5}" cy="{y}" r="3" fill="#FFFFFF" stroke="{INK}" stroke-width="1"/>')
    p.append(f'<rect x="{CX - 70}" y="372" width="40" height="34" fill="none" stroke="{darker("#A9CBEA", .75)}" stroke-width="3"/>')
    p.append(f'<rect x="{CX - 66}" y="360" width="32" height="42" rx="4" fill="#FFFFFF" stroke="{INK}" stroke-width="3"/>')
    p.append(f'<rect x="{CX - 62}" y="366" width="24" height="10" rx="2" fill="#1E1E24"/>')
    p.append(f'<path d="M{CX - 60},384 L{CX - 40},384 M{CX - 60},392 L{CX - 44},392" stroke="#999" stroke-width="2.5"/>')
    # cinto
    p.append(f'<rect x="{CX - 86}" y="568" width="172" height="16" fill="#6B4226" stroke="{INK}" stroke-width="3"/>')
    p.append(f'<rect x="{CX - 10}" y="566" width="20" height="20" rx="3" fill="#C9C9C9" stroke="{INK}" stroke-width="3"/>')
    # braço esquerdo normal, direito segurando tablet à frente
    p += arms(c, right=[(CX + 78, 330), (CX + 116, 440), (CX + 52, 546)])
    p.append(f'<g transform="rotate(-8 {CX + 60} 480)">'
             f'<rect x="{CX + 14}" y="430" width="92" height="120" rx="10" fill="#2B2D33" stroke="{INK}" stroke-width="{SW}"/>'
             f'<rect x="{CX + 22}" y="440" width="76" height="98" rx="4" fill="#7FB3E0"/>'
             f'<path d="M{CX + 30},520 L{CX + 46},500 L{CX + 58},512 L{CX + 74},488 L{CX + 90},520 Z" fill="#FFFFFF" opacity=".75"/></g>')
    p.append(f'<circle cx="{CX + 52}" cy="546" r="21" fill="{c["skin"]}" stroke="{INK}" stroke-width="{SW}"/>')
    # relógio prata no pulso esquerdo
    p.append(f'<rect x="{CX - 120}" y="520" width="26" height="12" rx="3" fill="#D0D3D8" stroke="{INK}" stroke-width="2.5"/>')
    p += head(c)
    p += nose_mouth(c)
    p += eyes(c)
    p += brows(c)
    # cabelo penteado para trás com volume
    p.append(f'<path d="M{CX - 74},176 Q{CX - 80},150 {CX - 72},130 L{CX - 62},176 Z" fill="#5A3C25"/>')
    p.append(f'<path d="M{CX + 74},176 Q{CX + 80},150 {CX + 72},130 L{CX + 62},176 Z" fill="#5A3C25"/>')
    p.append(shape(f"M{CX - 72},150 Q{CX - 82},72 {CX - 6},66 Q{CX + 78},62 {CX + 76},146 "
                   f"Q{CX + 60},120 {CX + 30},116 Q{CX},112 {CX - 30},116 Q{CX - 60},120 {CX - 72},150 Z", "#8A5C38"))
    for dx in (-40, -12, 16):
        p.append(f'<path d="M{CX + dx},112 Q{CX + dx + 8},88 {CX + dx + 26},78" stroke="#6B4528" stroke-width="3" fill="none"/>')
    return svg("Vinicius — vendedor", p)


def ricardo():
    c = dict(skin="#EBC3A3", shirt="#24345A", sleeve_color="#24345A", pants="#C8B48A",
             shoes="#6B4226", shoulder=116, waist=116, hip=80, leg_w=58,
             eye="#4A3626", brow="#9A9A9A", brow_w=7, mouth="flat", brow_raise=(10, 0),
             head_rx=80, head_ry=86)
    p, _ = body(c)
    # barriguinha
    p.append(f'<path d="M{CX - 104},430 Q{CX - 128},520 {CX - 100},580 L{CX + 100},580 Q{CX + 128},520 {CX + 104},430 Z" fill="#24345A"/>')
    p.append(f'<path d="M{CX - 104},430 Q{CX - 128},520 {CX - 100},580 M{CX + 104},430 Q{CX + 128},520 {CX + 100},580" '
             f'stroke="{INK}" stroke-width="{SW}" fill="none"/>')
    # gola polo
    p.append(shape(f"M{CX - 34},298 L{CX - 2},334 L{CX - 22},348 L{CX - 46},306 Z", "#2E4270"))
    p.append(shape(f"M{CX + 34},298 L{CX + 2},334 L{CX + 22},348 L{CX + 46},306 Z", "#2E4270"))
    p.append(f'<path d="M{CX},334 L{CX},388" stroke="{INK}" stroke-width="3"/>')
    p.append(f'<path d="M{CX - 112},578 L{CX + 112},578" stroke="#5A3A22" stroke-width="10"/>')
    # braços cruzados? -> braço esquerdo na cintura, direito normal com relógio dourado
    p += arms(c, left=[(CX - 92, 330), (CX - 150, 440), (CX - 104, 520)])
    p.append(f'<rect x="{CX + 104}" y="522" width="30" height="14" rx="4" fill="#D4A62A" stroke="{INK}" stroke-width="2.5"/>')
    p += head(c)
    # barba grisalha curta
    p.append(shape(f"M{CX - 76},206 Q{CX - 78},290 {CX},296 Q{CX + 78},290 {CX + 76},206 "
                   f"L{CX + 64},214 Q{CX + 58},250 {CX + 30},256 Q{CX},248 {CX - 30},256 Q{CX - 58},250 {CX - 64},214 Z",
                   "#B5B5B5"))
    p.append(shape(f"M{CX - 30},{HEAD_Y + 62} Q{CX},{HEAD_Y + 48} {CX + 30},{HEAD_Y + 62} Q{CX},{HEAD_Y + 56} {CX - 30},{HEAD_Y + 62} Z", "#B5B5B5"))
    p += nose_mouth(c)
    p += eyes(c)
    # óculos
    for s in (-1, 1):
        p.append(f'<rect x="{CX + s * 30 - 20}" y="{HEAD_Y}" width="40" height="28" rx="8" fill="#FFFFFF" '
                 f'fill-opacity=".15" stroke="#111" stroke-width="4"/>')
    p.append(f'<path d="M{CX - 10},{HEAD_Y + 10} Q{CX},{HEAD_Y + 4} {CX + 10},{HEAD_Y + 10}" stroke="#111" stroke-width="4" fill="none"/>')
    p.append(f'<path d="M{CX - 50},{HEAD_Y + 8} L{CX - 78},{HEAD_Y + 4} M{CX + 50},{HEAD_Y + 8} L{CX + 78},{HEAD_Y + 4}" stroke="#111" stroke-width="4"/>')
    p += brows(c)
    # cabelo grisalho com entradas
    p.append(shape(f"M{CX - 80},186 Q{CX - 88},104 {CX},98 Q{CX + 88},104 {CX + 80},186 "
                   f"L{CX + 70},186 Q{CX + 68},146 {CX + 52},132 Q{CX + 42},110 {CX + 20},114 "
                   f"Q{CX},126 {CX - 20},114 Q{CX - 42},110 {CX - 52},132 Q{CX - 68},146 {CX - 70},186 Z",
                   "#B9B9B9"))
    return svg("Ricardo — cliente cético", p)


def lucas():
    c = dict(skin="#6E4428", shirt="#1E1E21", sleeve_color="#8EB2D6", sleeve="full",
             pants="#CDBB94", shoes="#FFFFFF", shoe_sole="#D9D9D9", shoulder=104, waist=94,
             hip=70, leg_w=58, eye="#2A1A10", brow="#140F0C", brow_w=7, mouth="big",
             head_rx=76, head_ry=86)
    p, _ = body(c)
    # bolsos cargo
    for s in (-1, 1):
        p.append(f'<rect x="{CX + s * 48 - 18}" y="690" width="36" height="44" rx="4" fill="{darker("#CDBB94", .9)}" '
                 f'stroke="{INK}" stroke-width="3"/>')
    # jaqueta jeans aberta sobre camiseta preta
    p.append(shape(f"M{CX - 104},340 Q{CX - 104},300 {CX - 64},298 L{CX - 30},298 L{CX - 40},590 L{CX - 100},590 Z", "#8EB2D6"))
    p.append(shape(f"M{CX + 104},340 Q{CX + 104},300 {CX + 64},298 L{CX + 30},298 L{CX + 40},590 L{CX + 100},590 Z", "#8EB2D6"))
    for s in (-1, 1):
        p.append(f'<rect x="{CX + s * 68 - 18}" y="360" width="36" height="26" fill="none" stroke="#6E94BB" stroke-width="3"/>')
        p.append(f'<circle cx="{CX + s * 68}" cy="376" r="3" fill="#C9A25A"/>')
    # braço direito segurando celular filmando
    p += arms(c, right=[(CX + 82, 330), (CX + 128, 420), (CX + 96, 380)])
    p.append(f'<rect x="{CX + 80}" y="320" width="34" height="62" rx="6" fill="#2B2D33" stroke="{INK}" stroke-width="{SW}"/>')
    p.append(f'<circle cx="{CX + 90}" cy="332" r="5" fill="#5A6E8C"/>')
    p.append(f'<circle cx="{CX + 96}" cy="380" r="21" fill="{c["skin"]}" stroke="{INK}" stroke-width="{SW}"/>')
    p += head(c)
    # fone de ouvido no pescoço
    p.append(f'<path d="M{CX - 48},300 Q{CX},340 {CX + 48},300" stroke="#F2F2F2" stroke-width="10" fill="none"/>')
    p.append(f'<path d="M{CX - 48},300 Q{CX},340 {CX + 48},300" stroke="{INK}" stroke-width="2" fill="none"/>')
    for s in (-1, 1):
        p.append(f'<ellipse cx="{CX + s * 50}" cy="300" rx="14" ry="18" fill="#F2F2F2" stroke="{INK}" stroke-width="{SW}"/>')
    # barba rala
    p.append(f'<path d="M{CX - 70},210 Q{CX - 66},262 {CX},276 Q{CX + 66},262 {CX + 70},210 '
             f'Q{CX + 56},256 {CX},262 Q{CX - 56},256 {CX - 70},210 Z" fill="#140F0C" opacity=".35"/>')
    p += nose_mouth(c)
    p += eyes(c)
    p += brows(c)
    # cabelo crespo curto com degradê e risquinho
    p.append(f'<path d="M{CX - 78},184 Q{CX - 82},124 {CX - 60},110 L{CX - 66},184 Z" fill="#3A2A20" opacity=".8"/>')
    p.append(f'<path d="M{CX + 78},184 Q{CX + 82},124 {CX + 60},110 L{CX + 66},184 Z" fill="#3A2A20" opacity=".8"/>')
    p.append(shape(f"M{CX - 70},150 Q{CX - 76},76 {CX},74 Q{CX + 76},76 {CX + 70},150 "
                   f"Q{CX + 56},126 {CX},124 Q{CX - 56},126 {CX - 70},150 Z", "#141010"))
    for x, y in ((-44, 100), (-20, 90), (6, 88), (32, 94), (54, 108), (-56, 122), (-30, 110), (-4, 104), (22, 106), (46, 120)):
        p.append(f'<circle cx="{CX + x}" cy="{y}" r="4" fill="#2C2420"/>')
    p.append(f'<path d="M{CX - 52},106 L{CX - 30},132" stroke="{c["skin"]}" stroke-width="3"/>')
    return svg("Lucas — cliente jovem", p)


def fernanda():
    c = dict(skin="#B27B53", shirt="#6E7B3F", sleeve_color="#6E7B3F", sleeve="long",
             pants="#4A6A9A", shoes="#ECE6DA", shoe_sole="#B9B2A4", shoulder=92, waist=74,
             hip=72, leg_w=50, eye="#3A2416", brow="#2E1B12", brow_w=5, mouth="lips",
             lip="#A8494A", head_rx=74, head_ry=84, blush="#C86B5A")
    hair = "#3B2418"
    p = []
    # rabo de cavalo atrás
    p.append(shape(f"M{CX + 50},230 Q{CX + 110},260 {CX + 92},360 Q{CX + 80},380 {CX + 70},350 Q{CX + 80},280 {CX + 40},250 Z", hair))
    b, _ = body(c)
    p += b
    # decote
    p.append(f'<path d="M{CX - 26},300 Q{CX},330 {CX + 26},300" stroke="{INK}" stroke-width="{SW}" fill="none"/>')
    # alça da bolsa transversal + bolsa
    p.append(f'<path d="M{CX - 70},304 L{CX + 76},560" stroke="#5A3A24" stroke-width="10"/>')
    p.append(shape(f"M{CX + 54},540 L{CX + 116},540 Q{CX + 124},600 {CX + 108},612 L{CX + 62},612 Q{CX + 46},600 {CX + 54},540 Z", "#7A4E30"))
    p.append(f'<path d="M{CX + 54},560 L{CX + 116},560" stroke="{INK}" stroke-width="3"/>')
    p.append(f'<circle cx="{CX + 85}" cy="566" r="4" fill="#D4A62A"/>')
    p += arms(c, right=[(CX + 70, 330), (CX + 110, 440), (CX + 80, 530)])
    # chaveiro com brinquedinho na mão
    p.append(f'<path d="M{CX + 80},530 L{CX + 84},572" stroke="#999" stroke-width="3"/>')
    p.append(f'<circle cx="{CX + 84}" cy="580" r="9" fill="#F2C14E" stroke="{INK}" stroke-width="2.5"/>')
    p.append(f'<circle cx="{CX + 80}" cy="530" r="21" fill="{c["skin"]}" stroke="{INK}" stroke-width="{SW}"/>')
    p += head(c)
    p += nose_mouth(c)
    p += eyes(c)
    # cílios
    for s in (-1, 1):
        x = CX + s * 30
        p.append(f'<path d="M{x + s * 10},{HEAD_Y + 4} L{x + s * 16},{HEAD_Y - 1}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
    p += brows(c)
    # cabelo ondulado preso
    p.append(shape(f"M{CX - 78},210 Q{CX - 92},110 {CX - 30},92 Q{CX + 40},78 {CX + 76},130 Q{CX + 88},170 {CX + 78},214 "
                   f"Q{CX + 68},150 {CX + 30},132 Q{CX + 6},150 {CX - 30},140 Q{CX - 66},150 {CX - 68},214 Z", hair))
    p.append(f'<path d="M{CX - 50},112 Q{CX - 20},124 {CX + 10},104 M{CX + 20},100 Q{CX + 46},112 {CX + 60},132" '
             f'stroke="#5A3A28" stroke-width="3" fill="none"/>')
    p.append(f'<circle cx="{CX + 66}" cy="232" r="8" fill="#6E7B3F" stroke="{INK}" stroke-width="2.5"/>')
    return svg("Fernanda — cliente mãe", p)


def juliana():
    c = dict(skin="#F2CEB2", shirt="#FFFFFF", sleeve_color="#D9C3A0", sleeve="full",
             pants="#1F1F22", shoes="#1F1F22", shoulder=96, waist=74, hip=70, leg_w=48,
             eye="#8A5A34", brow="#8A6A3E", brow_w=5, mouth="lips", lip="#C98E7E",
             head_rx=72, head_ry=84, blush="#E9A08C")
    hair = "#B8925A"
    p = []
    # parte de trás do chanel
    p.append(shape(f"M{CX - 86},170 Q{CX - 96},270 {CX - 70},292 L{CX + 70},292 Q{CX + 96},270 {CX + 86},170 Z", darker(hair, .85)))
    b, _ = body(c)
    p += b
    # blazer oversized aberto
    p.append(shape(f"M{CX - 106},340 Q{CX - 106},298 {CX - 60},296 L{CX - 28},300 L{CX - 22},430 L{CX - 46},610 L{CX - 108},610 Z", "#D9C3A0"))
    p.append(shape(f"M{CX + 106},340 Q{CX + 106},298 {CX + 60},296 L{CX + 28},300 L{CX + 22},430 L{CX + 46},610 L{CX + 108},610 Z", "#D9C3A0"))
    p.append(shape(f"M{CX - 28},300 L{CX - 54},380 L{CX - 22},430 Z", "#C9B28C"))
    p.append(shape(f"M{CX + 28},300 L{CX + 54},380 L{CX + 22},430 Z", "#C9B28C"))
    p.append(f'<circle cx="{CX - 34}" cy="500" r="6" fill="#8A6A3E" stroke="{INK}" stroke-width="2"/>')
    p += arms(c, left=[(CX - 74, 330), (CX - 120, 430), (CX - 92, 520)])
    p += head(c)
    p += nose_mouth(c)
    p += eyes(c)
    for s in (-1, 1):
        x = CX + s * 30
        p.append(f'<path d="M{x + s * 10},{HEAD_Y + 4} L{x + s * 16},{HEAD_Y - 1}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
    p += brows(c)
    # brincos dourados
    for s in (-1, 1):
        p.append(f'<circle cx="{CX + s * 72}" cy="{HEAD_Y + 38}" r="6" fill="#D4A62A" stroke="{INK}" stroke-width="2"/>')
    # chanel loiro com franja lateral
    p.append(shape(f"M{CX - 84},250 Q{CX - 100},120 {CX - 20},90 Q{CX + 70},80 {CX + 90},170 Q{CX + 94},230 {CX + 84},262 "
                   f"L{CX + 66},262 Q{CX + 70},170 {CX + 40},130 Q{CX - 10},160 {CX - 66},150 Q{CX - 70},200 {CX - 66},250 Z", hair))
    p.append(f'<path d="M{CX - 60},150 Q{CX - 10},150 {CX + 40},130" stroke="#9A7646" stroke-width="3" fill="none"/>')
    # óculos de sol na cabeça
    for s in (-1, 1):
        p.append(f'<ellipse cx="{CX + s * 28}" cy="104" rx="22" ry="14" fill="#1F1F22" stroke="{INK}" stroke-width="3"/>')
    p.append(f'<path d="M{CX - 6},102 L{CX + 6},102" stroke="#1F1F22" stroke-width="4"/>')
    return svg("Juliana — cliente arquiteta", p)


ELENCO = {
    "01-gilberto": gilberto,
    "02-pedro": pedro,
    "03-vinicius": vinicius,
    "04-ricardo": ricardo,
    "05-lucas": lucas,
    "06-fernanda": fernanda,
    "07-juliana": juliana,
}

if __name__ == "__main__":
    for nome, fn in ELENCO.items():
        (OUT / f"{nome}.svg").write_text(fn(), encoding="utf-8")
        print("ok", nome)
