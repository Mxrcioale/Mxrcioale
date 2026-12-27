"""Gera todas as artes do perfil em ../artes.  Uso: python gerador/gerar.py

Para trocar textos, mexa nas constantes logo abaixo e rode de novo.
"""
import math
import random
from pathlib import Path

from pixel import (CAIXOTE, CACHECOL, CHAMA, COR, COROA, CORACAO, CORPO, CORPO_PISCA,
                   GATO, ICONES, MOEDA, PARADO, PERGAMINHO, PERNAS, PULO, SLIME,
                   SLIME_CHATO, TOCHA, Tela, largura, pixels_texto)

NOME = "MXRCIOALE"
CLASSE = "DEV DE JOGOS"
MODO = "CRIATIVO"
INVENTARIO = [  # (ícone, nome, descrição de até 28 letras)
    ("unity", "UNITY", "ONDE OS MUNDOS NASCEM"),
    ("roblox", "ROBLOX", "UM BLOCO DE CADA VEZ"),
    ("blender", "BLENDER", "A ROSQUINHA É OBRIGATÓRIA"),
    ("csharp", "C#", "FEITIÇOS PARA A UNITY"),
    ("luau", "LUAU", "MAGIA LUNAR DO ROBLOX"),
    ("git", "GIT", "PONTO DE SALVAMENTO"),
]
FIM = "CONTINUE?"

SAIDA = Path(__file__).resolve().parent.parent / "artes"
SAIDA.mkdir(exist_ok=True)
QUIETO = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def arte(linhas, troca=None):
    return Tela().sprite(linhas, troca=troca).svg()


def em(conteudo, x=0, y=0, s=1, attrs=""):
    t = f"translate({x} {y})" + (f" scale({s})" if s != 1 else "")
    return f'<g transform="{t}"{" " + attrs if attrs else ""}>{conteudo}</g>'


def salvar(nome, larg, alt, vb, titulo, css, corpo):
    (SAIDA / nome).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{larg}" height="{alt}" viewBox="{vb}" '
        f'role="img" aria-label="{titulo}" shape-rendering="crispEdges"><title>{titulo}</title>'
        f"<style>{css}{QUIETO}</style>{corpo}</svg>", encoding="utf-8")


def canto(w, h, p=1):
    """Contorno com cantos de pixel."""
    return (f"M{2*p} 0H{w-2*p}V{p}H{w-p}V{2*p}H{w}V{h-2*p}H{w-p}V{h-p}H{w-2*p}V{h}"
            f"H{2*p}V{h-p}H{p}V{h-2*p}H0V{2*p}H{p}V{p}H{2*p}z")


def moldura(x, y, w, h, fundo, borda=COR["w"], p=4):
    return (f'<path transform="translate({x} {y})" fill="{COR["k"]}" d="{canto(w, h, p)}"/>'
            f'<path transform="translate({x+p} {y+p})" fill="{borda}" d="{canto(w-2*p, h-2*p, p)}"/>'
            f'<path transform="translate({x+2*p} {y+2*p})" fill="{fundo}" d="{canto(w-4*p, h-4*p, p)}"/>')


def frase(s, x, y, cor, esc=3, meio=False):
    if meio:
        x -= largura(s, esc) / 2
    return em(Tela().texto(s, 0, 0, cor).svg(), x, y, esc)


def heroi(pernas, pisca=False):
    return arte((CORPO_PISCA if pisca else CORPO) + pernas)


PISCAR = ("@keyframes a1{0%,94%{opacity:1}94.1%,100%{opacity:0}}"
          "@keyframes a2{0%,94%{opacity:0}94.1%,100%{opacity:1}}"
          ".o1{animation:a1 4s step-end infinite}.o2{opacity:0;animation:a2 4s step-end infinite}"
          "@keyframes resp{0%,100%{transform:translateY(0)}50%{transform:translateY(1px)}}"
          ".resp{animation:resp 1.2s steps(2,jump-none) infinite}"
          "@keyframes q2{0%{opacity:1}50%,100%{opacity:0}}"
          ".f1{animation:q2 .5s step-end infinite}.f2{opacity:0;animation:q2 .5s -.25s step-end infinite}")


def heroi_parado():
    corpo = (f'<g class="o1">{arte(CORPO)}</g><g class="o2">{arte(CORPO_PISCA)}</g>')
    cach = (f'<g class="f1">{em(arte(CACHECOL[0]), -3, 9)}</g>'
            f'<g class="f2">{em(arte(CACHECOL[1]), -3, 9)}</g>')
    return f'{em(arte(PARADO), 0, 13)}<g class="resp">{cach}{corpo}</g>'


# ------------------------------------------------------------------ paisagem
CEU = ["#2b2a5c", "#45367a", "#75458a", "#b5547f", "#e8705f", "#f79a5f", "#ffc676"]


def ceu(larg, alt, limites):
    """Faixas de céu com pontilhado entre uma cor e outra."""
    defs, faixas, pontos = "", f'<rect width="{larg}" height="{alt}" fill="{CEU[-1]}"/>', ""
    y = 0
    for n, lim in enumerate(limites):
        faixas += f'<rect y="{y}" width="{larg}" height="{lim-y}" fill="{CEU[n]}"/>'
        defs += (f'<pattern id="d{n}" width="4" height="4" patternUnits="userSpaceOnUse" y="{lim}"><path fill="{CEU[n]}" '
                 'd="M0 0h3v1h-3zM0 1h1v1h-1zM2 1h1v1h-1zM1 2h1v1h-1zM3 2h1v1h-1zM0 3h1v1h-1z"/></pattern>')
        pontos += f'<rect y="{lim}" width="{larg}" height="4" fill="url(#d{n})"/>'
        y = lim
    return f"<defs>{defs}</defs>{faixas}{pontos}"


def disco(raio, cor):
    t = Tela()
    for y in range(-raio, raio):
        for x in range(-raio, raio):
            if (x + .5) ** 2 + (y + .5) ** 2 <= raio ** 2:
                t.ponto(x, y, cor)
    return t.svg()


def serra(tam, base, picos, escuro, claro, neve=None):
    """Montanhas que emendam nas pontas; o lado direito pega o sol."""
    t = Tela()
    for x in range(tam):
        melhor, dono = -99, None
        for (px, h, inc) in picos:
            for k in (-tam, 0, tam):
                alt = h - abs(x - (px + k)) * inc
                if alt > melhor:
                    melhor, dono = alt, (px + k, h)
        topo = max(2, int(melhor))
        for y in range(topo):
            fundo = dono[1] - y
            borda = dono[0] + ((y * 7) % 5) - 2 + int(fundo * .12)
            cor = claro if x > borda else escuro
            if neve and y > dono[1] - 7 - (x * 3 % 4) and dono[1] > 24:
                cor = neve[1] if x > borda else neve[0]
            t.ponto(x, base - 1 - y, cor)
    return t.svg()


def pinheiros(tam, base, lista, escuro, claro):
    t = Tela()
    for x in range(tam):
        h = int(5 + 2 * math.sin(2 * math.pi * 3 * x / tam) + 1.5 * math.sin(2 * math.pi * 7 * x / tam))
        t.ret(x, base - h, 1, h, escuro)
    for (cx, alt) in lista:
        for j in range(alt):
            meia = (j % 5) * .7 + j * .28
            for i in range(-int(meia), int(meia) + 1):
                cor = claro if i > meia * .25 and j % 5 != 4 else escuro
                t.ponto((cx + i) % tam, base - 4 - alt + j, cor)
    return t.svg()


def chao(tam, y0, alt):
    rnd = random.Random(7)
    t = Tela()
    t.ret(0, y0, tam, alt, "#5b3350")
    for x in range(tam):
        t.ret(x, y0, 1, 2, "l")
        t.ret(x, y0 + 2, 1, 1 + rnd.choice([0, 1, 1, 2]), "d")
        if rnd.random() < .22:
            t.ponto(x, y0, "#8fdca0")
        if rnd.random() < .12:
            t.ponto(x, y0 - 1, "l")
    for _ in range(26):
        x, y, w = rnd.randrange(2, tam - 8), rnd.randrange(y0 + 6, y0 + alt - 1), rnd.choice([2, 3, 4])
        t.ret(x, y, w, 1, "#7c4a66").ret(x, y + 1, w, 1, "#41244a")
    for x, c in ((14, "g"), (52, "s"), (121, "w"), (186, "s")):  # florzinhas
        t.ponto(x, y0 - 1, "d"), t.ponto(x, y0 - 2, "d")
        for dx, dy in ((-1, -3), (1, -3), (0, -4), (0, -2)):
            t.ponto(x + dx, y0 + dy, c)
        t.ponto(x, y0 - 3, "w" if c != "w" else "g")
    return t.svg()


NUVENS = [
    ["......wwwww.........", "...wwwwwwwwwww......", "..wwwwwwwwwwwwwwww..", "wwwwwwwwwwwwwwwwwwww", ".xxxxxxxxxxxxxxxxxx."],
    ["....wwww......", "..wwwwwwwww...", "wwwwwwwwwwwwww", ".xxxxxxxxxxxx."],
]


# ------------------------------------------------------------------ 1. abertura
def abertura():
    W, H, CHAO, XP, P = 210, 96, 80, 37, 6.0
    css = [PISCAR]
    pct = lambda w: round((w - XP) / W * 100, 2)

    def some(nome, p):      # visível até p%
        css.append(f"@keyframes {nome}{{0%{{opacity:1}}{p}%,100%{{opacity:0}}}}")

    def surge(nome, p, q=100):  # visível entre p% e q%
        fim = f"{q}%,100%{{opacity:0}}" if q < 100 else "100%{opacity:1}"
        css.append(f"@keyframes {nome}{{0%{{opacity:0}}{p}%{{opacity:1}}{fim}}}")

    css.append("@keyframes anda{to{transform:translateX(-210px)}}"
               f".mundo{{animation:anda {P}s linear infinite}}"
               ".serra{animation:anda 90s linear infinite}.mata{animation:anda 24s linear infinite}"
               ".nuv{animation:anda 140s linear infinite}"
               "@keyframes pisca{0%,100%{opacity:1}50%{opacity:.15}}.est{animation:pisca 3s steps(3) infinite}")

    fundo = ceu(W, H, [12, 24, 35, 46, 56, 66])
    rnd = random.Random(3)
    estrelas = ""
    for n in range(26):
        x, y = rnd.randrange(4, W - 4), rnd.randrange(2, 34)
        op = 1 if y < 20 else .6
        forma = f"M{x} {y}h1v1h-1z" if n % 5 else f"M{x} {y-1}h1v3h-1zM{x-1} {y}h3v1h-3z"
        estrelas += f'<path class="est" style="animation-delay:-{rnd.random()*3:.1f}s" opacity="{op}" fill="{COR["w"]}" d="{forma}"/>'
    sol = em(f'<g opacity=".25">{disco(23, "#ffe3a0")}</g>{disco(18, "#ffe3a0")}', 176, 62)

    nuv = (em(arte(NUVENS[0]), 20, 40) + em(arte(NUVENS[1]), 92, 58, 1, 'opacity=".7"')
           + em(arte(NUVENS[1]), 150, 36, 1, 'opacity=".8"'))
    dupla = lambda idn, c, cl: (f'<g class="{cl}"><g id="{idn}">{c}</g><use href="#{idn}" x="{W}"/></g>')
    far = serra(W, CHAO, [(18, 30, .9), (52, 22, .8), (88, 34, 1), (126, 25, .8), (160, 31, .95), (194, 21, .8)],
                "#6b4486", "#a3588a", ("#c9a2c4", "#ffe0c4"))
    mata = pinheiros(W, CHAO, [(8, 15), (19, 10), (45, 17), (57, 12), (83, 9), (104, 16), (113, 11),
                               (140, 14), (151, 18), (178, 10), (196, 16)], "#1d3f56", "#2f7069")

    # --- objetos do mundo: cada um passa pelo herói quando chega em XP
    def objeto(w, normal, depois="", nome=None):
        """normal: antes de encostar no herói; depois: do encontro em diante."""
        if nome is None:
            return "".join(em(normal, w + k, 0) for k in (-W, 0, W))
        p = pct(w)
        some(nome, p), surge(nome + "d", p)
        css.append(f".{nome}{{animation:{nome} {P}s step-end infinite}}"
                   f".{nome}d{{opacity:0;animation:{nome}d {P}s step-end infinite}}")
        out = em(normal, w + W, 0) + em(f'<g class="{nome}">{normal}</g>', w, 0)
        if depois:
            out += em(f'<g class="{nome}d">{depois}</g>', w, 0) + em(depois, w - W, 0)
        return out

    css.append("@keyframes gira{0%{transform:scaleX(1)}25%{transform:scaleX(.6)}50%{transform:scaleX(.2)}75%{transform:scaleX(.6)}100%{transform:scaleX(1)}}"
               ".gira{transform-box:fill-box;transform-origin:center;animation:gira .8s step-end infinite}"
               "@keyframes amassa{0%,100%{transform:scale(1,1)}50%{transform:scale(1.08,.86)}}"
               ".amassa{transform-box:fill-box;transform-origin:50% 100%;animation:amassa .7s steps(3) infinite}")
    moeda = arte(MOEDA)
    moedas = [(81, 56), (90, 47), (99, 56), (171, 53), (208, 72), (220, 72), (232, 72)]
    objs = objeto(90, em(arte(CAIXOTE), -5, CHAO - 10))
    objs += objeto(160, em(f'<g class="amassa">{arte(SLIME)}</g>', -7, CHAO - 9),
                   em(arte(SLIME_CHATO), -8, CHAO - 3), "sl")
    brilho = Tela()
    for dx, dy in ((0, -5), (0, 5), (-5, 0), (5, 0), (-3, -3), (3, 3), (-3, 3), (3, -3)):
        brilho.ponto(dx, dy, "G"), brilho.ponto(dx + (dx > 0) - (dx < 0), dy, "w")
    faiscas = brilho.svg()
    for n, (w, y) in enumerate(moedas):
        nome = f"m{n}"
        contato = w - 4
        objs += "".join([
            em(f'<g class="gira">{moeda}</g>', w + W - 4, y - 4),
            em(f'<g class="{nome}"><g class="gira">{moeda}</g></g>', w - 4, y - 4),
            em(f'<g class="{nome}f">{faiscas}</g>', w, y)])
        p = pct(contato)
        some(nome, p), surge(nome + "f", p, round(p + 3, 2))
        css.append(f".{nome}{{animation:{nome} {P}s step-end infinite}}"
                   f".{nome}f{{opacity:0;animation:{nome}f {P}s step-end infinite}}")
    mundo = (f'<g class="mundo"><g id="ch">{chao(W, CHAO, H-CHAO)}</g><use href="#ch" x="{W}"/>{objs}</g>')

    # --- herói: pula o caixote, pisa no slime e quica
    c1, c2 = pct(90), pct(160)
    sobe, desce = "cubic-bezier(.33,.67,.67,1)", "cubic-bezier(.33,0,.67,.33)"
    passos = [(0, 0, None), (c1 - 7.5, 0, sobe), (c1, -25, desce), (c1 + 7.5, 0, None),
              (c2 - 13.1, 0, sobe), (c2 - 5.9, -22, desce), (c2, -7, sobe), (c2 + 5.1, -18, desce),
              (c2 + 11.6, 0, None), (100, 0, None)]
    css.append("@keyframes pula{" + "".join(
        f"{p:.2f}%{{transform:translateY({y}px){';animation-timing-function:'+f if f else ''}}}" for p, y, f in passos)
        + f"}}.pula{{animation:pula {P}s linear infinite}}")
    ar = [(c1 - 7.5, c1 + 7.5), (c2 - 13.1, c2 + 11.6)]
    css.append("@keyframes noar{0%{opacity:0}" + "".join(f"{a:.2f}%{{opacity:1}}{b:.2f}%{{opacity:0}}" for a, b in ar)
               + "100%{opacity:0}}@keyframes nochao{0%{opacity:1}" + "".join(
                   f"{a:.2f}%{{opacity:0}}{b:.2f}%{{opacity:1}}" for a, b in ar) + "100%{opacity:1}}"
               f".noar{{opacity:0;animation:noar {P}s step-end infinite}}.nochao{{animation:nochao {P}s step-end infinite}}"
               "@keyframes q4{0%{opacity:1}25%,100%{opacity:0}}.q{opacity:0;animation:q4 .4s step-end infinite}")
    corre = "".join(
        f'<g class="q" style="animation-delay:{-.4+n*.1:.1f}s"{" opacity=" + chr(34) + "1" + chr(34) if n == 0 else ""}>'
        f'{em(arte(CORPO) , 0, n % 2)}{em(arte(p), 0, 13)}</g>' for n, p in enumerate(PERNAS))
    css.append("@media (prefers-reduced-motion:reduce){.q:first-child{opacity:1}}")
    cach = (f'<g class="f1">{em(arte(CACHECOL[0]), -4, 9)}</g><g class="f2">{em(arte(CACHECOL[1]), -4, 9)}</g>')
    jog = em(f'<g class="pula">{cach}<g class="nochao">{corre}</g>'
             f'<g class="noar">{arte(CORPO)}{em(arte(PULO), 0, 13)}</g></g>', XP - 8, CHAO - 16)

    # --- título
    css.append("@keyframes onda{0%,12%,100%{transform:translateY(0)}6%{transform:translateY(-3px)}}"
               ".lt{animation:onda 5s steps(12) infinite}")
    x, letras = (W - largura(NOME, 3)) / 2, ""
    x = int(x)
    for n, ch in enumerate(NOME):
        frente = Tela()
        for (i, j) in pixels_texto(ch):
            for a in range(3):
                for b in range(3):
                    yy = j * 3 + b
                    frente.ponto(i * 3 + a, yy, "#fffaf0" if yy < 9 else "#ffe58a" if yy < 15 else "#ffb547")
        sombra = Tela()
        for (a, b) in frente.px:
            sombra.ponto(a, b, "m"), sombra.ponto(a, b + 1, "m"), sombra.ponto(a, b + 2, "m")
        sombra.contorno("k")
        letras += em(f'<g class="lt" style="animation-delay:{n*.12:.2f}s">{sombra.svg()}{frente.svg()}</g>', x, 15)
        x += largura(ch, 3) + 3
    lt = largura(CLASSE) + 14
    faixa = (em(f'<path fill="{COR["k"]}" d="{canto(lt, 13)}"/>'
                f'<path fill="{COR["m"]}" d="M-5 3h6v11h-6l0 -3h2v-5h-2z M{lt-1} 3h6v3h-2v5h2v3h-6z"/>'
                f'<path fill="{COR["k"]}" d="{canto(lt, 13)}"/><path transform="translate(1 1)" fill="{COR["c"]}" d="{canto(lt-2, 11)}"/>'
                + em(Tela().texto(CLASSE, 0, 0, "k").svg(), 7, 4)
                + em(Tela().texto(CLASSE, 0, 0, "w").svg(), 7, 3), int((W - lt) / 2), 41))

    # --- placar
    placar = "".join(em(Tela().sprite(CORACAO).contorno("k").svg(), 7 + n * 9, 5) for n in range(3))
    placar += em(Tela().sprite(MOEDA).contorno("k").svg(), W - 34, 4)
    pontos = [0] + [pct(w - 4) for w, _ in moedas] + [100]
    for n in range(len(moedas) + 1):
        a, b = pontos[n], pontos[n + 1]
        regra = (f"0%{{opacity:1}}{b}%,100%{{opacity:0}}" if n == 0 else
                 f"0%{{opacity:0}}{a}%{{opacity:1}}" + (f"{b}%,100%{{opacity:0}}" if b < 100 else "100%{opacity:1}"))
        css.append(f"@keyframes n{n}{{{regra}}}.n{n}{{{'opacity:0;' if n else ''}animation:n{n} {P}s step-end infinite}}")
        placar += em(f'<g class="n{n}">{Tela().texto(f"x0{n}", 0, 0, "w").contorno("k").svg()}</g>', W - 24, 4)

    corpo = (f'<defs><clipPath id="tela"><path d="{canto(W, H)}"/></clipPath></defs><g clip-path="url(#tela)">'
             f'{fundo}{estrelas}{sol}{dupla("nv", nuv, "nuv")}{dupla("sr", far, "serra")}{dupla("mt", mata, "mata")}'
             f'{mundo}{jog}{faixa}{letras}{placar}</g>')
    salvar("abertura.svg", 840, 384, f"0 0 {W} {H}",
           f"{NOME}, {CLASSE.lower()}: um herói encapuzado corre, pula caixotes e coleta moedas ao pôr do sol",
           "".join(css), corpo)


# ------------------------------------------------------------------ 2. menu
def menu():
    W, H = 840, 456
    css = [PISCAR, "@keyframes desl{to{transform:translate(32px,32px)}}.desl{animation:desl 6s linear infinite}"]
    corpo = (f'<defs><pattern id="los" width="32" height="32" patternUnits="userSpaceOnUse">'
             f'<path fill="#343268" d="M12 4h8v4h4v4h4v8h-4v4h-4v4h-8v-4h-4v-4h-4v-8h4v-4h4z"/></pattern>'
             f'<clipPath id="dentro"><path transform="translate(8 8)" d="{canto(W-16, H-16, 4)}"/></clipPath></defs>')
    corpo += moldura(0, 0, W, H, COR["i"])
    corpo += f'<g clip-path="url(#dentro)"><rect class="desl" x="-32" y="-32" width="{W+64}" height="{H+64}" fill="url(#los)"/></g>'

    # retrato
    px, py, pw, ph = 32, 32, 248, 228
    corpo += moldura(px, py, pw, ph, CEU[4])
    cena = (f'<rect width="58" height="53" fill="{CEU[2]}"/><rect y="14" width="58" height="39" fill="{CEU[3]}"/>'
            f'<rect y="25" width="58" height="28" fill="{CEU[4]}"/><rect y="34" width="58" height="19" fill="{CEU[5]}"/>'
            + em(disco(8, "#ffe3a0"), 11, 17)
            + em(serra(58, 45, [(8, 16, .9), (34, 11, .8), (52, 19, 1)], "#6b4486", "#a3588a"), 0, 0)
            + em(chao(58 * 4, 45, 9), 0, 0))
    corpo += (f'<defs><clipPath id="ret"><path transform="translate({px+8} {py+8})" d="{canto(pw-16, ph-16, 4)}"/></clipPath></defs>'
              f'<g clip-path="url(#ret)">{em(cena, px+8, py+8, 4)}{em(heroi_parado(), px+68, py+ph-8-32-128+4, 8)}</g>')
    corpo += frase(NOME, 156, 284, COR["g"], 4, True)
    for n, (rot, val) in enumerate((("CLASSE", CLASSE), ("MODO", MODO))):
        y = 328 + n * 58
        corpo += frase(rot, 40, y, COR["s"], 2.5) + frase(val, 40, y + 23, COR["w"], 3)

    # inventário
    x0, y0, sw, sh, gap = 312, 78, 156, 140, 14
    corpo += frase("INVENTÁRIO", x0, 40, COR["g"], 3)
    n_it, T = len(INVENTARIO), len(INVENTARIO) * 2.5
    pos = []
    for n, (ic, nome, _) in enumerate(INVENTARIO):
        x, y = x0 + (n % 3) * (sw + gap), y0 + (n // 3) * (sh + gap)
        pos.append((x, y))
        corpo += moldura(x, y, sw, sh, "#232150", "#5a4f8f")
        corpo += em(f'<g class="ic ic{n}">{arte(ICONES[ic])}</g>', x + sw / 2 - 40, y + 18, 5)
        corpo += frase(nome, x + sw / 2, y + 106, COR["w"], 3, True)
    fatia = 100 / n_it
    css.append("@keyframes cur{" + "".join(
        f"{n*fatia:.2f}%{{transform:translate({x-pos[0][0]}px,{y-pos[0][1]}px)}}" for n, (x, y) in enumerate(pos))
        + f"}}.cur{{animation:cur {T}s step-end infinite}}"
        "@keyframes pulo{0%,50%,100%{transform:translateY(0)}25%{transform:translateY(-1px)}75%{transform:translateY(1px)}}")
    q = 24
    cantos = (f"M0 {q}V8H4V4H8V0H{q}V8H8V{q}z M{sw-q} 0H{sw-8}V4H{sw-4}V8H{sw}V{q}H{sw-8}V8H{sw-q}z "
              f"M{sw} {sh-q}V{sh-8}H{sw-4}V{sh-4}H{sw-8}V{sh}H{sw-q}V{sh-8}H{sw-8}V{sh-q}z "
              f"M{q} {sh}H8V{sh-4}H4V{sh-8}H0V{sh-q}H8V{sh-8}H{q}z")
    corpo += em(f'<g class="cur"><path fill="{COR["g"]}" d="{cantos}"/></g>', *pos[0])
    yd = y0 + 2 * (sh + gap) + 2
    corpo += moldura(x0, yd, W - 32 - x0, 44, COR["k"], "#5a4f8f")
    for n, (_, _, desc) in enumerate(INVENTARIO):
        a, b = n * fatia, (n + 1) * fatia
        regra = (("0%{opacity:0}" if n else "") + f"{a:.2f}%{{opacity:1}}"
                 + (f"{b:.2f}%,100%{{opacity:0}}" if n < n_it - 1 else "100%{opacity:1}"))
        css.append(f"@keyframes t{n}{{{regra}}}.t{n}{{{'opacity:0;' if n else ''}animation:t{n} {T}s step-end infinite}}"
                   f"@keyframes s{n}{{{regra.replace('opacity:0', 'transform:none').replace('opacity:1', 'transform:translateY(-1px)')}}}"
                   f".ic{n}{{animation:s{n} {T}s step-end infinite}}")
        corpo += f'<g class="t{n}">{frase(desc, (x0 + W - 32) / 2, yd + 14, COR["w"], 2.5, True)}</g>'
    itens = ", ".join(n for _, n, _ in INVENTARIO)
    salvar("menu.svg", W, H, f"0 0 {W} {H}",
           f"Ficha do personagem {NOME}. Classe: {CLASSE.lower()}. Inventário: {itens}", "".join(css), corpo)


# ------------------------------------------------------------------ 3. placas
def placa(arquivo, texto, icone, tam):
    lt = largura(texto, 4)
    W, H = lt + 124, 72
    corpo = (f'<path fill="{COR["m"]}" d="M0 20h24v44H0v-12h8v-20H0z M{W} 20h-24v44h24v-12h-8v-20h8z"/>'
             + em(moldura(0, 0, W - 32, 64, COR["i"]), 16, 0)
             + em(icone, 36, 32 - tam[1] * 1.5, 3)
             + frase(texto, 82, 25, COR["k"], 4) + frase(texto, 82, 22, COR["g"], 4))
    salvar(arquivo, W, H, f"0 0 {W} {H}", texto.capitalize(), PISCAR, corpo)


# ------------------------------------------------------------------ 4. masmorra
def parede(W, H, piso, luz=1.0):
    base, junta, claro = ("#33305f", "#25234a", "#3f3b72") if luz == 1 else ("#1c1a3a", "#15132e", "#211f43")
    t = Tela().ret(0, 0, W, piso, base)
    rnd = random.Random(11)
    for j in range(0, piso, 7):
        t.ret(0, j + 6, W, 1, junta)
        desl = 0 if (j // 7) % 2 else 7
        for x in range(desl, W, 14):
            t.ret(x, j, 1, 6, junta)
            if rnd.random() < .3:
                t.ret(x + 2, j + 1, rnd.choice([3, 5, 8]), 1, claro)
    chao_c = ("#54407f", "#3b2f66", "#6a5396") if luz == 1 else ("#25204a", "#1b1838", "#2c2756")
    t.ret(0, piso, W, H - piso, chao_c[0]).ret(0, piso, W, 1, chao_c[2])
    for j in range(piso + 4, H, 5):
        t.ret(0, j, W, 1, chao_c[1])
    for x in range(0, W, 18):
        t.ret(x + (4 if x % 36 else 0), piso + 1, 1, 3, chao_c[1]).ret(x + 9, piso + 5, 1, 4, chao_c[1])
    return t.svg()


def tocha(x, y):
    halo = "".join(f'<g opacity="{o}">{disco(r, "#ffb547")}</g>' for r, o in ((20, .05), (14, .07), (8, .12)))
    return em(f'<g class="halo">{halo}</g>', x + 1, y - 2) + em(arte(TOCHA), x, y) + em(
        f'<g class="f1">{arte(CHAMA[0])}</g><g class="f2">{arte(CHAMA[1])}</g>', x - 1, y - 5)


HALO = "@keyframes halo{0%,100%{opacity:1}40%{opacity:.7}70%{opacity:.9}}.halo{animation:halo 1.1s steps(3) infinite}"


def cena(arquivo, titulo, css, dentro, luz=1.0):
    W, H, PISO = 210, 60, 48
    corpo = (f'<defs><clipPath id="c"><path d="{canto(W, H)}"/></clipPath></defs>'
             f'<g clip-path="url(#c)">{parede(W, H, PISO, luz)}{dentro}</g>')
    salvar(arquivo, 840, 240, f"0 0 {W} {H}", titulo, PISCAR + HALO + css, corpo)


def cenas():
    piso = 48
    heroi_em = lambda x: em(heroi_parado(), x, piso - 14)
    # duas passagens
    porta = Tela()
    porta.ret(0, 4, 30, 32, "#1b1938").ret(2, 2, 26, 2, "#1b1938").ret(5, 0, 20, 2, "#1b1938")
    porta.ret(3, 6, 24, 30, "r").ret(5, 4, 20, 2, "r")
    for x in (8, 14, 20):
        porta.ret(x, 5, 1, 31, "q")
    porta.ret(3, 11, 24, 2, "#6f6a94").ret(3, 27, 24, 2, "#6f6a94").ret(22, 19, 2, 4, "g")
    arco = Tela()
    arco.ret(-2, 4, 38, 32, "#6a5396").ret(1, 1, 32, 3, "#6a5396").ret(5, -1, 24, 2, "#6a5396")
    arco.ret(2, 5, 30, 31, "#0e0c20").ret(5, 3, 24, 2, "#0e0c20").ret(8, 2, 18, 1, "#0e0c20")
    for n in range(4):
        arco.ret(2 + n * 2, 33 - n * 4, 30 - n * 4, 3, ["#4a3d78", "#352c5c", "#231d42", "#17132e"][n])
    olhos = Tela().ret(13, 11, 2, 2, "g").ret(20, 11, 2, 2, "g")
    cena("masmorra-entrada.svg", "Uma sala de pedra com uma porta de madeira e uma escada escura",
         "@keyframes ol{0%,60%{opacity:0}62%,80%{opacity:1}81%,83%{opacity:0}84%,96%{opacity:1}97%,100%{opacity:0}}"
         ".ol{animation:ol 6s step-end infinite}",
         em(porta.svg(), 34, piso - 36) + em(arco.svg() + f'<g class="ol">{olhos.svg()}</g>', 142, piso - 36)
         + tocha(20, 22) + tocha(76, 22) + tocha(130, 22) + tocha(188, 22) + heroi_em(97))

    # slime rei
    rei = (f'<g class="gosma">{em(arte(SLIME), 0, 12, 4)}{em(arte(COROA), 17, 2, 3)}</g>')
    cena("masmorra-slime.svg", "Um slime gigante de coroa bloqueia o caminho do herói",
         "@keyframes gosma{0%,100%{transform:scale(1,1)}50%{transform:scale(1.04,.92)}}"
         ".gosma{transform-box:fill-box;transform-origin:50% 100%;animation:gosma 1.4s ease-in-out infinite}",
         tocha(24, 20) + tocha(184, 20) + em(rei, 112, piso - 46) + heroi_em(52))

    # olhos no escuro
    ol = Tela().ret(3, 6, 2, 2, "g").ret(10, 6, 2, 2, "g")
    cena("masmorra-olhos.svg", "Dois olhos amarelos brilham na escuridão",
         "@keyframes ab{0%,44%{opacity:1}45%,49%{opacity:0}50%,88%{opacity:1}89%,92%{opacity:0}93%,100%{opacity:1}}"
         ".ab{animation:ab 5s step-end infinite}",
         f'<rect width="210" height="60" fill="#0b0a1a" opacity=".55"/>'
         + em(f'<g class="ab">{ol.svg()}</g>', 116, piso - 30, 2) + heroi_em(56), luz=.3)

    # gato
    halo = "".join(f'<g opacity="{o}">{disco(r, "#ffb547")}</g>' for r, o in ((74, .07), (56, .07), (38, .08)))
    cor = Tela().sprite(CORACAO).svg()
    cena("masmorra-gato.svg", "A luz da tocha revela um gato laranja sentado no escuro",
         "@keyframes sobe{0%{transform:translateY(0);opacity:0}15%{opacity:1}80%{opacity:1}100%{transform:translateY(-16px);opacity:0}}"
         ".sobe{opacity:0;animation:sobe 2.4s steps(12) infinite}",
         em(f'<g class="halo">{halo}</g>', 81, 22) + tocha(80, 24) + em(arte(GATO), 116, piso - 30, 2)
         + em(f'<g class="sobe">{cor}</g>', 158, 22) + em(f'<g class="sobe" style="animation-delay:1.2s">{cor}</g>', 106, 18)
         + heroi_em(56), luz=.3)

    # baú
    bau = Tela()
    bau.ret(0, 0, 34, 10, "q").ret(2, 1, 30, 8, "#2a1626").ret(0, 0, 34, 2, "r")
    bau.ret(3, 8, 28, 4, "g").ret(6, 6, 9, 3, "g").ret(18, 5, 8, 4, "g").ret(8, 7, 3, 1, "G").ret(20, 6, 3, 1, "G").ret(27, 8, 2, 2, "c").ret(14, 8, 2, 2, "B")
    bau.ret(0, 12, 34, 14, "q").ret(2, 13, 30, 11, "r").ret(2, 13, 30, 1, "R").ret(2, 18, 30, 1, "q")
    bau.ret(5, 12, 3, 14, "y").ret(26, 12, 3, 14, "y").ret(14, 12, 6, 7, "g").ret(16, 14, 2, 3, "k")
    raios = "".join(f'<path fill="#ffe58a" opacity=".16" d="M0 0L{math.cos(a)*90:.1f} {math.sin(a)*90:.1f}L{math.cos(a+.2)*90:.1f} {math.sin(a+.2)*90:.1f}z"/>'
                    for a in [n * math.pi / 6 for n in range(12)])
    solta = ""
    for n, (x, d) in enumerate(((88, 0), (98, .5), (108, 1), (93, 1.4), (113, .8), (103, 1.8))):
        solta += em(f'<g class="voa" style="animation-delay:{d}s">{arte(MOEDA)}</g>', x, 22)
    cena("masmorra-bau.svg", "Um baú aberto cheio de moedas, com raios de luz",
         "@keyframes voa{0%{transform:translateY(0);opacity:0}10%{opacity:1}80%{opacity:1}100%{transform:translateY(-26px);opacity:0}}"
         ".voa{opacity:0;animation:voa 2.2s ease-out infinite}"
         "@keyframes roda{to{transform:rotate(30deg)}}.roda{animation:roda 5s linear infinite}",
         em(f'<g class="roda" shape-rendering="auto">{raios}</g>', 105, 30) + tocha(24, 20) + tocha(184, 20)
         + solta + em(bau.svg(), 88, piso - 24) + heroi_em(56))


# ------------------------------------------------------------------ 5. cobrinha
def cobrinha():
    COLS, LINS, L = 53, 7, 15
    W, H, X0, Y0 = 840, 154, 24, 25
    letras = {(x + (COLS - largura(FIM)) // 2, y) for x, y in pixels_texto(FIM)}
    niveis = ["#2a2852", "#3f3573", "#5f4a94", "#8a62b0", "#b98bd0"]
    rnd = random.Random(21)
    passo, total = .03, COLS * LINS
    corrida = total * passo
    T = corrida + 6.5
    css, cel = [], ""
    caminho = []
    for c in range(COLS):
        caminho += [(c, r) for r in (range(LINS) if c % 2 == 0 else reversed(range(LINS)))]
    for n, (c, r) in enumerate(caminho):
        antes = niveis[rnd.choices(range(5), [5, 3, 3, 2, 1])[0]]
        depois = COR["g"] if (c, r) in letras else "#232147"
        p = n * passo / T * 100
        css.append(f"@keyframes k{n}{{0%{{fill:{antes}}}{p:.2f}%,97%{{fill:{depois}}}100%{{fill:{antes}}}}}")
        cel += (f'<path fill="{depois}" style="animation-name:k{n}" '
                f'd="M{X0+c*L} {Y0+r*L}h12v12h-12z"/>')
    # a cobra: cada gomo repete o caminho com um pequeno atraso
    fim = 100 * corrida / T
    quadros = [f"0%{{transform:translate({X0-L}px,{Y0}px)}}"]
    for c in range(COLS):
        a, b = (0, LINS - 1) if c % 2 == 0 else (LINS - 1, 0)
        for r, k in ((a, 0), (b, LINS - 1)):
            t = (c * LINS + k + 1) * passo / T * 100
            quadros.append(f"{t:.3f}%{{transform:translate({X0+c*L}px,{Y0+r*L}px)}}")
    quadros.append(f"{fim+2:.2f}%,100%{{transform:translate({W+60}px,{Y0+(LINS-1)*L}px)}}")
    css.append("@keyframes cobra{" + "".join(quadros) + "}"
               f".co{{transform:translate(-90px,0);animation:cobra {T:.2f}s linear infinite}}"
               f".cel path{{animation:{T:.2f}s step-end infinite}}")
    gomos = ""
    for n in range(8, -1, -1):
        cor = "#8fdca0" if n == 0 else COR["l"] if n < 5 else COR["d"]
        f = 0 if n < 6 else (n - 5)
        olho = f'<path fill="{COR["k"]}" d="M3 4h2v3h-2zM8 4h2v3h-2z"/>' if n == 0 else ""
        gomos += (f'<g class="co" style="animation-delay:{n*passo:.2f}s"><path fill="{cor}" '
                  f'd="M{f} {f}h{13-2*f}v{13-2*f}h-{13-2*f}z"/>{olho}</g>')
    corpo = (f'<defs><clipPath id="v"><path transform="translate(8 8)" d="{canto(W-16, H-16, 4)}"/></clipPath></defs>'
             + moldura(0, 0, W, H, "#1b1938") + f'<g clip-path="url(#v)"><g class="cel">{cel}</g>{gomos}</g>')
    salvar("continue.svg", W, H, f"0 0 {W} {H}", "Uma cobrinha come os quadradinhos e revela a palavra Continue?",
           "".join(css), corpo)


if __name__ == "__main__":
    abertura()
    menu()
    placa("placa-missoes.svg", "MISSÕES", arte(PERGAMINHO), (10, 10))
    placa("placa-masmorra.svg", "MASMORRA DE BOLSO",
          em(arte(TOCHA), 4, 6) + em(f'<g class="f1">{arte(CHAMA[0])}</g><g class="f2">{arte(CHAMA[1])}</g>', 3, 1), (10, 12))
    cenas()
    cobrinha()
    for f in sorted(SAIDA.glob("*.svg")):
        print(f"{f.name:26} {f.stat().st_size/1024:6.1f} KB")
