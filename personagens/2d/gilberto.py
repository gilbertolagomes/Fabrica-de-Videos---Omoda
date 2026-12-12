#!/usr/bin/env python3
"""Gilberto 2D — personagem principal, desenhado sob medida a partir da foto.

Medidas tiradas da foto de referência (proporções relativas à largura do rosto):
  - olhos: centros a ~45% da largura do rosto um do outro, sorrindo (pálpebra
    inferior levantada);
  - sobrancelhas: grossas, arco suave, ponta externa afinando;
  - nariz: largo (~29% do rosto), ponta arredondada;
  - bigode: cheio e reto, mais largo que a boca, cobrindo o lábio de cima;
  - barba: costeleta → faixa na mandíbula → queixo bem cheio e comprido
    (passa do contorno do queixo); pele livre nas laterais da boca;
  - cabelo: preto, curto, linha da testa quase reta, topo jogado para trás,
    laterais mais curtas.

Variações para animação (dublagem / piscada):
  boca:  "sorriso" | "fechada" | "aberta" | "o"
  olhos: "abertos" | "fechados"
"""
import math
import random

INK = "#26262B"
SW = 4

# paleta
PELE = "#E4AE88"
PELE_SOMBRA = "#CF9672"
PELE_LUZ = "#F0C4A2"
RUBOR = "#E58F76"
CABELO = "#1A1512"
CABELO_LUZ = "#3B322C"
CABELO_LATERAL = "#2C2521"
BARBA = "#1D1714"
POLO = "#F8F8F5"
POLO_SOMBRA = "#E0E1E6"
JEANS = "#2E3C5A"
JEANS_SOMBRA = "#24304A"
OURO = "#D4A62A"


# ------------------------------------------------------------------ geometria
def curva(pts, n=8):
    """Catmull-Rom aberta: curva suave passando por todos os pontos."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    out.append(pts[-1])
    return out


def tufos(pts, amp, lado=1, semente=1, a_partir=0, ate=None):
    """Transforma a borda em pelos: pontos alternados saem pela normal."""
    rnd = random.Random(semente)
    out = []
    ate = len(pts) if ate is None else ate
    for i, (x, y) in enumerate(pts):
        if a_partir <= i < ate and i % 2 == 1 and 0 < i < len(pts) - 1:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L, dx / L
            a = amp * (0.55 + 0.45 * rnd.random()) * lado
            out.append((x + nx * a, y + ny * a))
        else:
            out.append((x, y))
    return out


def d(pts, fechar=True):
    s = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return s + (" Z" if fechar else "")


def path(dd, fill="none", stroke=None, sw=SW, extra=""):
    st = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"' if stroke else ""
    return f'<path d="{dd}" fill="{fill}"{st} {extra}/>'


def espelho(pts):
    return [(400 - x, y) for x, y in pts]


# ------------------------------------------------------------------ cabeça
ROSTO = curva([(124, 150), (132, 112), (160, 92), (200, 86), (240, 92), (268, 112), (276, 150),
               (279, 196), (279, 238), (273, 272), (258, 298), (232, 316), (200, 322), (168, 316),
               (142, 298), (127, 272), (121, 238), (121, 196), (124, 150)], 6)


def orelhas():
    k = []
    for lado in (1, -1):
        cx = 200 - lado * 86
        k.append(f'<ellipse cx="{cx}" cy="214" rx="13" ry="23" fill="{PELE}" stroke="{INK}" stroke-width="{SW}" '
                 f'transform="rotate({lado * -8} {cx} 214)"/>')
        k.append(path(f"M{cx - lado * 2},202 Q{cx - lado * 7},214 {cx - lado * 1},228", stroke=PELE_SOMBRA, sw=3))
    return k


def rosto_base():
    k = [path(d(ROSTO), PELE, INK)]
    k.append(f'<clipPath id="g-rosto"><path d="{d(ROSTO)}"/></clipPath>')
    g = []
    # sombra lateral (luz vindo da esquerda)
    g.append(path(d(curva([(266, 130), (270, 190), (266, 240), (252, 282), (226, 310), (226, 330), (300, 330), (300, 130)], 6)),
                  PELE_SOMBRA, extra='opacity=".55"'))
    # sombra suave sob o cabelo
    g.append(path("M110,128 Q200,112 290,128 L290,142 Q200,126 110,142 Z", PELE_SOMBRA, extra='opacity=".22"'))
    # barba rala nas bochechas/baixo do rosto
    g.append(path(d(curva([(118, 222), (140, 250), (170, 262), (230, 262), (260, 250), (282, 222), (282, 330), (118, 330)], 6)),
                  BARBA, extra='opacity=".10"'))
    # ruborizado das maçãs
    for x in (151, 249):
        g.append(f'<ellipse cx="{x}" cy="232" rx="17" ry="9" fill="{RUBOR}" opacity=".32"/>')
    k.append('<g clip-path="url(#g-rosto)">' + "".join(g) + "</g>")
    return k


def barba():
    fora = curva([(122, 214), (122, 240), (127, 270), (139, 298), (156, 324), (177, 339), (200, 344),
                  (223, 339), (244, 324), (261, 298), (273, 270), (278, 240), (278, 214)], 6)
    fora = tufos(fora, 2.4, lado=1, semente=3, a_partir=22, ate=len(fora) - 22)
    dentro = curva([(272, 214), (269, 240), (263, 262), (255, 284), (246, 306), (236, 317), (226, 308),
                    (220, 294), (209, 290), (200, 292), (191, 290), (180, 294), (174, 308), (164, 317),
                    (154, 306), (145, 284), (137, 262), (131, 240), (128, 214)], 5)
    dentro = tufos(dentro, 1.8, lado=1, semente=7)
    k = []
    # costeleta → mandíbula: barba curta/rala perto da orelha (vai engrossando para baixo)
    for pts in ([(119, 188), (120, 218), (126, 246), (136, 244), (133, 216), (132, 190)],):
        for pp in (pts, espelho(pts)):
            k.append(path(d(curva(pp, 4)), BARBA, extra='opacity=".55"'))
    k.append(path(d(fora + dentro), BARBA))
    k.append(path(d(fora, False), stroke=INK, sw=3.2))
    # fios de brilho no queixo
    k.append(path("M186,318 Q192,328 196,334 M204,316 Q208,326 212,332 M172,310 Q176,318 182,324 "
                  "M226,312 Q224,320 220,326", stroke="#3A302B", sw=2.2))
    # ligação ralinha do bigode até a mandíbula
    for pts in ([(150, 266), (142, 270), (139, 286), (146, 288), (154, 276)],):
        for pp in (pts, espelho(pts)):
            k.append(path(d(curva(pp, 4)), BARBA, extra='opacity=".28"'))
    return k


def linhas_do_sorriso():
    return [path("M178,238 Q162,248 158,268", stroke=PELE_SOMBRA, sw=3.2),
            path("M222,238 Q238,248 242,268", stroke=PELE_SOMBRA, sw=3.2)]


def boca(tipo):
    k = []
    if tipo == "sorriso":
        k.append(path("M168,263 Q200,271 232,263 Q229,282 200,286 Q171,282 168,263 Z", "#4A1A1A", INK, 3))
        k.append(path("M170,263 Q200,270 230,263 L228,276 Q200,282 172,276 Z", "#FBFBF6"))
        k.append(path("M186,270 L186,279 M200,271 L200,281 M214,270 L214,279", stroke="#D9D6CF", sw=1.6))
        k.append(path("M170,279 Q200,292 230,279 Q228,291 200,296 Q172,291 170,279 Z", "#B4625B", INK, 2.6))
        k.append(path("M188,290 Q200,293 212,290", stroke="#CF8078", sw=2.2))
    elif tipo == "fechada":
        k.append(path("M168,266 Q200,280 232,266", stroke=INK, sw=3.4))
        k.append(path("M178,276 Q200,288 222,276 Q214,290 200,291 Q186,290 178,276 Z", "#B4625B", INK, 2.4))
    elif tipo == "aberta":
        k.append(path("M170,263 Q200,270 230,263 Q232,296 200,304 Q168,296 170,263 Z", "#4A1A1A", INK, 3))
        k.append(path("M172,263 Q200,269 228,263 L227,272 Q200,277 173,272 Z", "#FBFBF6"))
        k.append(f'<ellipse cx="200" cy="294" rx="17" ry="8" fill="#C4524E"/>')
        k.append(path("M168,282 Q200,312 232,282 Q230,306 200,311 Q170,306 168,282 Z", "#B4625B", INK, 2.6))
    elif tipo == "o":
        k.append(f'<ellipse cx="200" cy="279" rx="15" ry="16" fill="#B4625B" stroke="{INK}" stroke-width="2.6"/>')
        k.append(f'<ellipse cx="200" cy="280" rx="8.5" ry="10" fill="#4A1A1A"/>')
    return k


def bigode():
    topo = curva([(146, 268), (152, 259), (166, 253), (184, 251), (200, 254), (216, 251), (234, 253),
                  (248, 259), (254, 268)], 5)
    baixo = curva([(257, 272), (246, 269), (232, 267), (216, 267), (200, 269), (184, 267), (168, 267),
                   (154, 269), (143, 272)], 5)
    baixo = tufos(baixo, 2.2, lado=-1, semente=11)
    return [path(d(topo + baixo), BARBA, INK, 2.6),
            path("M170,256 Q182,252 194,255 M206,255 Q218,252 230,256", stroke="#3A302B", sw=2)]


def nariz():
    return [
        path("M204,206 Q210,222 214,232 L209,233 Q205,220 202,206 Z", PELE_SOMBRA, extra='opacity=".8"'),
        path("M196,206 Q193,220 190,228", stroke=PELE_SOMBRA, sw=2.6),
        f'<ellipse cx="200" cy="234" rx="11" ry="8" fill="{PELE_LUZ}" opacity=".6"/>',
        path("M183,231 C172,232 172,246 185,246 Q193,250 200,249 Q207,250 215,246 C228,246 228,232 217,231",
             stroke=INK, sw=3.2),
        f'<ellipse cx="191" cy="243" rx="4.5" ry="2.4" fill="#6A3424"/>',
        f'<ellipse cx="209" cy="243" rx="4.5" ry="2.4" fill="#6A3424"/>',
    ]


def olhos(tipo):
    k = []
    for i, lado in enumerate((1, -1)):
        cx = 200 - lado * 37
        ex, ix = cx - lado * 17, cx + lado * 17      # canto externo / interno
        if tipo == "fechados":
            k.append(path(f"M{ex},{203} Q{cx},{210} {ix},{202}", stroke=INK, sw=3.6))
            k.append(path(f"M{ex + lado * 3},{214} Q{cx},{219} {ix - lado * 3},{212}", stroke=PELE_SOMBRA, sw=2))
            continue
        olho = f"M{ex},204 Q{cx - lado * 2},188 {ix},201 Q{cx},211 {ex},204 Z"
        k.append(f'<clipPath id="g-olho{i}"><path d="{olho}"/></clipPath>')
        k.append(path(olho, "#FFFFFF"))
        k.append(f'<g clip-path="url(#g-olho{i})">'
                 f'<circle cx="{cx + lado * 1}" cy="201" r="8" fill="#4A2A18"/>'
                 f'<circle cx="{cx + lado * 1}" cy="201" r="4" fill="#120C08"/>'
                 f'<circle cx="{cx + lado * 1 + 3}" cy="198" r="2.2" fill="#FFFFFF"/>'
                 f'<path d="M{ex - 5},190 L{ix + 5},190 L{ix + 5},197 Q{cx},193 {ex - 5},199 Z" fill="#000" opacity=".12"/></g>')
        # pálpebra de cima (cílios) com leve “rabinho” externo
        k.append(path(f"M{ex - lado * 2},206 Q{cx - lado * 2},185 {ix + lado * 1},201", stroke=INK, sw=3.8))
        k.append(path(f"M{ex - lado * 2},206 L{ex - lado * 6},208", stroke=INK, sw=3))
        # pálpebra de baixo levantada (olho sorrindo) + bolsinha
        k.append(path(f"M{ex + lado * 3},207 Q{cx},212 {ix - lado * 2},204", stroke=PELE_SOMBRA, sw=2))
        k.append(path(f"M{ex + lado * 2},215 Q{cx},219 {ix - lado * 5},213", stroke=PELE_SOMBRA, sw=1.8, extra='opacity=".35"'))
    return k


def sobrancelhas():
    esq = curva([(191, 189), (189, 179), (177, 171), (160, 168), (146, 172), (135, 182), (148, 179),
                 (162, 177), (177, 180), (191, 189)], 5)
    esq = tufos(esq, 0.9, lado=1, semente=5, a_partir=4, ate=26)
    return [path(d(esq), CABELO), path(d(espelho(esq)), CABELO)]


def cabelo():
    k = []
    # laterais curtas (degradê) e costeletas
    for pts in ([(118, 150), (117, 178), (121, 196), (131, 194), (131, 150)],):
        for pp in (pts, espelho(pts)):
            k.append(path(d(curva(pp, 4)), CABELO_LATERAL))
    fora = curva([(120, 170), (118, 142), (125, 116), (143, 97), (170, 85), (200, 81), (232, 85),
                  (259, 97), (277, 116), (283, 142), (280, 170)], 6)
    fora = tufos(fora, 1.3, lado=-1, semente=21, a_partir=14, ate=len(fora) - 14)
    linha = curva([(272, 170), (270, 152), (263, 138), (245, 128), (222, 123), (200, 122), (178, 123),
                   (156, 128), (138, 138), (130, 152), (128, 170)], 6)
    linha = tufos(linha, 1.7, lado=-1, semente=13, a_partir=8, ate=len(linha) - 8)
    k.append(path(d(fora + linha), CABELO))
    k.append(path(d(fora, False), stroke=INK, sw=SW))
    # mechas penteadas para trás
    k.append(path("M152,122 Q162,104 186,92 M176,119 Q190,100 214,90 M205,119 Q220,101 244,95 "
                  "M232,122 Q246,110 264,108", stroke=CABELO_LUZ, sw=2.6))
    return k


def cabeca(boca_tipo="sorriso", olhos_tipo="abertos"):
    k = []
    k += orelhas()
    k += rosto_base()
    k += barba()
    k += linhas_do_sorriso()
    k += boca(boca_tipo)
    k += bigode()
    k += nariz()
    k += olhos(olhos_tipo)
    k += sobrancelhas()
    k += cabelo()
    return k


# ------------------------------------------------------------------ corpo
def corpo():
    k = []
    # calça jeans
    calca = ("M104,596 L296,596 L301,650 L294,886 L208,888 L203,668 Q200,660 197,668 L192,888 "
             "L106,886 L99,650 Z")
    k.append(path(calca, JEANS, INK))
    k.append(path("M197,668 L192,886 L176,886 L182,672 Z M203,668 L208,886 L222,886 L216,672 Z", JEANS_SOMBRA))
    k.append(path("M150,700 L148,880 M250,700 L252,880", stroke="#3A4A6C", sw=2))
    # tênis brancos
    for lado in (1, -1):
        cx = 200 - lado * 50
        k.append(path(f"M{cx - 54},914 Q{cx - 54},880 {cx - 26},878 L{cx + 26},878 Q{cx + 54},880 {cx + 54},914 Z",
                      "#FFFFFF", INK))
        k.append(f'<rect x="{cx - 54}" y="906" width="108" height="12" rx="6" fill="#D5D6DA" stroke="{INK}" stroke-width="3"/>')
        k.append(path(f"M{cx - 14},884 L{cx + 14},884 M{cx - 16},892 L{cx + 16},892", stroke="#BFC1C7", sw=2.4))
    # braços (atrás da camisa nas axilas)
    for lado in (1, -1):
        def X(x):
            return x if lado == 1 else 400 - x
        braco = f"M{X(72)},446 L{X(68)},520 Q{X(68)},562 {X(76)},602 L{X(102)},604 Q{X(106)},562 {X(108)},520 L{X(118)},452 Z"
        k.append(path(braco, PELE, INK))
        k.append(path(f"M{X(100)},470 Q{X(98)},540 {X(98)},600 L{X(104)},600 Q{X(106)},540 {X(112)},470 Z", PELE_SOMBRA,
                      extra='opacity=".6"'))
        mao = (f"M{X(74)},598 Q{X(66)},624 {X(70)},646 Q{X(76)},664 {X(91)},664 Q{X(106)},662 {X(108)},642 "
               f"L{X(105)},600 Z")
        k.append(path(mao, PELE, INK))
        k.append(path(f"M{X(102)},612 Q{X(114)},620 {X(112)},636 Q{X(110)},646 {X(102)},644", PELE, INK, 3))
        k.append(path(f"M{X(76)},646 Q{X(81)},653 {X(88)},651 M{X(80)},636 Q{X(86)},643 {X(94)},640", stroke=PELE_SOMBRA, sw=2.2))
    # pescoço (aparece no decote da polo)
    k.append(path("M166,290 L234,290 L236,400 L164,400 Z", PELE, INK))
    k.append(path("M166,300 Q200,350 234,300 L234,330 Q200,372 166,330 Z", PELE_SOMBRA, extra='opacity=".7"'))
    k.append(path("M188,368 q3,5 7,2 M206,372 q3,5 7,1 M196,382 q3,4 6,1", stroke=BARBA, sw=1.8, extra='opacity=".45"'))
    # gola de trás
    k.append(path("M158,340 Q200,312 242,340 L238,328 Q200,302 162,328 Z", POLO, INK, 3))
    # tronco da polo com o decote
    tronco = ("M166,336 L128,346 Q106,352 104,372 L102,470 L104,604 Q200,618 296,604 L298,470 L296,372 "
              "Q294,352 272,346 L234,336 L212,388 L188,388 Z")
    k.append(path(tronco, POLO, INK))
    k.append(path("M286,372 Q292,480 290,602 Q276,606 262,608 Q272,480 268,380 Z", POLO_SOMBRA))
    k.append(path("M120,470 Q128,520 122,580 M280,470 Q272,520 278,580", stroke=POLO_SOMBRA, sw=3))
    # carcela + botões + corrente
    k.append(path("M188,388 L212,388 L212,452 L188,452 Z", POLO, INK, 3))
    k.append(path("M200,388 L200,452", stroke=POLO_SOMBRA, sw=2))
    for y in (404, 432):
        k.append(f'<circle cx="200" cy="{y}" r="3.6" fill="#D7D8DC" stroke="{INK}" stroke-width="1.5"/>')
    k.append(path("M176,346 Q194,382 212,380 Q222,372 228,346", stroke=OURO, sw=2.6))
    # golas (abas)
    aba = [(172, 330), (146, 340), (150, 352), (184, 382), (195, 368)]
    for pp in (aba, espelho(aba)):
        k.append(path(d(curva(pp + [pp[0]], 4)), POLO, INK, 3))
    # selo genérico no peito (trocar pelo logo oficial na edição)
    k.append(f'<rect x="236" y="404" width="30" height="22" rx="5" fill="#1E1E24" stroke="{INK}" stroke-width="2.5"/>')
    # mangas
    for lado in (1, -1):
        def X(x):
            return x if lado == 1 else 400 - x
        manga = f"M{X(110)},350 Q{X(84)},356 {X(76)},384 L{X(66)},446 Q{X(92)},458 {X(120)},452 L{X(124)},404 Z"
        k.append(path(manga, POLO, INK))
        k.append(path(f"M{X(68)},436 Q{X(93)},447 {X(120)},442", stroke=POLO_SOMBRA, sw=3))
        k.append(path(f"M{X(108)},372 Q{X(114)},404 {X(112)},440", stroke=POLO_SOMBRA, sw=2.6))
    return k


def svg(boca_tipo="sorriso", olhos_tipo="abertos", viewbox="0 0 400 960", w=400, h=960, titulo="Gilberto — apresentador"):
    camadas = corpo() + cabeca(boca_tipo, olhos_tipo)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}" width="{w}" height="{h}">\n'
            f'  <title>{titulo}</title>\n  ' + "\n  ".join(camadas) + "\n</svg>\n")


BUSTO = dict(viewbox="40 50 320 420", w=640, h=840)

VARIACOES = {
    "busto-sorriso": dict(boca_tipo="sorriso"),
    "busto-boca-fechada": dict(boca_tipo="fechada"),
    "busto-boca-aberta": dict(boca_tipo="aberta"),
    "busto-boca-o": dict(boca_tipo="o"),
    "busto-piscando": dict(boca_tipo="sorriso", olhos_tipo="fechados"),
}

if __name__ == "__main__":
    from pathlib import Path
    out = Path(__file__).parent
    (out / "01-gilberto.svg").write_text(svg(), encoding="utf-8")
    pasta = out / "gilberto"
    pasta.mkdir(exist_ok=True)
    for nome, kw in VARIACOES.items():
        (pasta / f"{nome}.svg").write_text(svg(**kw, **BUSTO), encoding="utf-8")
    print("ok: 01-gilberto.svg +", len(VARIACOES), "variações em gilberto/")
