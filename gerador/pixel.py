"""Motor de pixel art em SVG: paleta, fonte, sprites e tela."""

COR = {
    "k": "#1b1938", "i": "#2e2c5e", "v": "#54407f", "p": "#8a4a86",
    "c": "#ee6352", "m": "#b93f4f", "C": "#ff8d73",
    "a": "#f0a04b", "o": "#c9722f", "g": "#ffc93c", "G": "#ffe58a", "y": "#d98e2b",
    "w": "#fff1cf", "x": "#d9c3b0", "z": "#a58ba0",
    "l": "#4fb286", "d": "#2f8a72", "e": "#1d4a56",
    "b": "#4f9bd9", "B": "#a5dcf7", "n": "#2f5f9e",
    "q": "#5e3440", "r": "#9c5a3c", "R": "#cf8a55",
    "s": "#f58fb0", "S": "#ffc0d3", "t": "#c95f8b",
}


class Tela:
    """Grade esparsa de pixels que vira <path> agrupado por cor."""

    def __init__(self):
        self.px = {}

    def ponto(self, x, y, cor):
        self.px[(int(x), int(y))] = COR.get(cor, cor)

    def ret(self, x, y, w, h, cor):
        for j in range(int(h)):
            for i in range(int(w)):
                self.ponto(x + i, y + j, cor)
        return self

    def sprite(self, linhas, x=0, y=0, troca=None):
        for j, linha in enumerate(linhas):
            for i, ch in enumerate(linha):
                if ch not in ". ":
                    self.ponto(x + i, y + j, (troca or {}).get(ch, ch))
        return self

    def texto(self, s, x, y, cor, esc=1):
        for (i, j) in pixels_texto(s):
            self.ret(x + i * esc, y + j * esc, esc, esc, cor)
        return self

    def contorno(self, cor, passo=1):
        base = set(self.px)
        for (x, y) in base:
            for dx in range(-passo, passo + 1):
                for dy in range(-passo, passo + 1):
                    if (x + dx, y + dy) not in base:
                        self.ponto(x + dx, y + dy, cor)
        return self

    def svg(self):
        por_cor = {}
        for (x, y), c in self.px.items():
            por_cor.setdefault(c, set()).add((x, y))
        partes = []
        for c, pts in por_cor.items():
            linhas = {}
            for (x, y) in pts:
                linhas.setdefault(y, []).append(x)
            abertos, rets = {}, []
            for y in sorted(linhas):
                xs = sorted(linhas[y])
                tiras, ini, ant = [], xs[0], xs[0]
                for x in xs[1:]:
                    if x != ant + 1:
                        tiras.append((ini, ant - ini + 1))
                        ini = x
                    ant = x
                tiras.append((ini, ant - ini + 1))
                novos = {}
                for t in tiras:
                    r = abertos.get(t)
                    if r and r[1] + r[3] == y:
                        r[3] += 1
                    else:
                        r = [t[0], y, t[1], 1]
                        rets.append(r)
                    novos[t] = r
                abertos = novos
            d = "".join(f"M{x} {y}h{w}v{h}h-{w}z" for x, y, w, h in rets)
            partes.append(f'<path fill="{c}" d="{d}"/>')
        return "".join(partes)


# ---------------------------------------------------------------- fonte 5x7
F = {
    "A": ".###. #...# #...# ##### #...# #...# #...#",
    "B": "####. #...# #...# ####. #...# #...# ####.",
    "C": ".#### #.... #.... #.... #.... #.... .####",
    "D": "####. #...# #...# #...# #...# #...# ####.",
    "E": "##### #.... #.... ####. #.... #.... #####",
    "F": "##### #.... #.... ####. #.... #.... #....",
    "G": ".#### #.... #.... #.### #...# #...# .####",
    "H": "#...# #...# #...# ##### #...# #...# #...#",
    "I": "### .#. .#. .#. .#. .#. ###",
    "J": "..### ....# ....# ....# #...# #...# .###.",
    "K": "#...# #..#. #.#.. ##... #.#.. #..#. #...#",
    "L": "#.... #.... #.... #.... #.... #.... #####",
    "M": "#...# ##.## #.#.# #.#.# #...# #...# #...#",
    "N": "#...# ##..# ##..# #.#.# #..## #..## #...#",
    "O": ".###. #...# #...# #...# #...# #...# .###.",
    "P": "####. #...# #...# ####. #.... #.... #....",
    "Q": ".###. #...# #...# #...# #.#.# #..#. .##.#",
    "R": "####. #...# #...# ####. #.#.. #..#. #...#",
    "S": ".#### #.... #.... .###. ....# ....# ####.",
    "T": "##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..",
    "U": "#...# #...# #...# #...# #...# #...# .###.",
    "V": "#...# #...# #...# #...# #...# .#.#. ..#..",
    "W": "#...# #...# #...# #.#.# #.#.# ##.## #...#",
    "X": "#...# #...# .#.#. ..#.. .#.#. #...# #...#",
    "Y": "#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..",
    "Z": "##### ....# ...#. ..#.. .#... #.... #####",
    "0": ".###. #...# #..## #.#.# ##..# #...# .###.",
    "1": ".#. ##. .#. .#. .#. .#. ###",
    "2": ".###. #...# ....# ..##. .#... #.... #####",
    "3": "####. ....# ....# .###. ....# ....# ####.",
    "4": "#..#. #..#. #..#. ##### ...#. ...#. ...#.",
    "5": "##### #.... ####. ....# ....# #...# .###.",
    "6": ".###. #.... #.... ####. #...# #...# .###.",
    "7": "##### ....# ...#. ..#.. ..#.. .#... .#...",
    "8": ".###. #...# #...# .###. #...# #...# .###.",
    "9": ".###. #...# #...# .#### ....# ....# .###.",
    "#": ".#.#. .#.#. ##### .#.#. ##### .#.#. .#.#.",
    "?": ".###. #...# ....# ..##. ..#.. ..... ..#..",
    "!": "# # # # # . #",
    ".": ". . . . . . #",
    ",": ".. .. .. .. .. .# #.",
    ":": ". . # . . # .",
    "-": "... ... ... ### ... ... ...",
    "x": "..... ..... #...# .#.#. ..#.. .#.#. #...#",
    " ": "... ... ... ... ... ... ...",
}
ACENTO = {
    "´": ["...#.", "..#.."], "~": [".##.#", "#.##."], "^": ["..#..", ".#.#."],
}
COMPOSTA = {"Á": "A´", "É": "E´", "Í": "I´", "Ó": "O´", "Ú": "U´",
            "Ã": "A~", "Õ": "O~", "Â": "A^", "Ê": "E^", "Ô": "O^"}


def pixels_texto(s):
    """Pixels (x, y) de um texto; acentos ficam em y negativo."""
    x, saida = 0, []
    for ch in s:
        marca, cedilha = None, ch == "Ç"
        if ch in COMPOSTA:
            ch, marca = COMPOSTA[ch]
        if cedilha:
            ch = "C"
        linhas = F[ch].split(" ")
        larg = len(linhas[0])
        for j, l in enumerate(linhas):
            saida += [(x + i, j) for i, c in enumerate(l) if c == "#"]
        if marca:
            desl = -1 if larg == 3 else 0
            for j, l in enumerate(ACENTO[marca]):
                saida += [(x + i + desl, j - 3) for i, c in enumerate(l) if c == "#"]
        if cedilha:
            saida += [(x + 2, 7), (x + 1, 8), (x + 2, 8)]
        x += larg + 1
    return saida


def largura(s, esc=1):
    t = 0
    for ch in s:
        base = COMPOSTA.get(ch, ch)[0]
        base = "C" if base == "Ç" else base
        t += len(F[base].split(" ")[0]) + 1
    return (t - 1) * esc


# ---------------------------------------------------------------- sprites
CORPO = [
    "....ccccc......",
    "...cCCcccccc...",
    "..cCCcccccccc..",
    "..cCccccckkkcc.",
    "..cccccckkkkkc.",
    "..ccccckkwkkwk.",
    "..ccccckkwkkwk.",
    "..mcccckkkkkkk.",
    "..mccccckkkkkc.",
    "...gGgggggggg..",
    "..mmccccccccc..",
    "..mmcccccccc...",
    "...mmcccccc....",
]
CORPO_PISCA = CORPO[:5] + ["..ccccckkkkkkk.", "..ccccckkwkkwk."] + CORPO[7:]
PERNAS = [
    ["...vvv..vvv....", "..vv......vv...", "..kk......kkk.."],
    ["....vvvvvv.....", "....vv..vv.....", "....kkk.kk....."],
    ["....vv.vvv.....", "...vv...vv.....", "..kkk...kkk...."],
    [".....vvvv......", ".....vvv.......", ".....kkkk......"],
]
PULO = ["...vvvv..vvv...", "..vv.......vkk.", "..kk..........."]
PARADO = ["....vv..vv.....", "....vv..vv.....", "....kkk.kkk...."]
CACHECOL = [
    ["gg....", ".gggg.", "...ggg"],
    [".ggg..", "gg.gg.", "....gg"],
]

SLIME = [
    "....bbbbbb....",
    "..bbBBBbbbbb..",
    ".bbBBbbbbbbbb.",
    ".bbBbbkbbkbbb.",
    "bbbbbbkbbkbbbb",
    "bbbbbbbbbbbbbb",
    "bbbbbbkkkkbbbb",
    "nbbbbbbbbbbbbn",
    ".nnnnnnnnnnnn.",
]
SLIME_CHATO = [
    "...bbBBbbbbbb...",
    ".bbbbkkbbkkbbbb.",
    "nnnnnnnnnnnnnnnn",
]
COROA = ["g..g..g", "gggGggg", "gcgGgcg", "yyyyyyy"]
MOEDA = [
    "..gggg..",
    ".gGGggy.",
    "gGwggggy",
    "gGwgyggy",
    "gGggyggy",
    "gggggggy",
    ".gggyyy.",
    "..yyyy..",
]
CORACAO = [".cc.cc.", "cCCcccc", "cCccccc", ".ccccc.", "..ccc..", "...c..."]
CAIXOTE = [
    "qqqqqqqqqq", "qRRRRRRRRq", "qRqrrrrqRq", "qRrqrrqrRq", "qRrrqqrrRq",
    "qRrrqqrrRq", "qRrqrrqrRq", "qRqrrrrqRq", "qRRRRRRRRq", "qqqqqqqqqq",
]

ICONES = {
    "unity": [
        ".......ww.......",
        ".....wwwwww.....",
        "...wwwwwwwwww...",
        ".wwwwwwwwwwwwww.",
        ".xxwwwwwwwwwwzz.",
        ".xxxxwwwwwwzzzz.",
        ".xxxxxxwwzzzzzz.",
        ".xxxxxxxzzzzzzz.",
        ".xxxxxxxzzzzzzz.",
        ".xxxxxxxzzzzzzz.",
        ".xxxxxxxzzzzzzz.",
        ".xxxxxxxzzzzzzz.",
        "...xxxxxzzzzz...",
        ".....xxxzzz.....",
        ".......xz.......",
    ],
    "roblox": [
        "................",
        "...CCCC..CCCC...",
        "...cccc..cccc...",
        "...cccm..cccm...",
        ".CCCCCCCCCCCCCC.",
        ".CccccccccccccC.",
        ".cccccccccccccm.",
        ".cccccccccccccm.",
        ".cccccccccccccm.",
        ".cccccccccccccm.",
        ".cccccccccccccm.",
        ".cccccccccccccm.",
        ".mmmmmmmmmmmmmm.",
        ".mmmmmmmmmmmmmm.",
        "................",
    ],
    "blender": [
        ".....ssssss.....",
        "...ssSSSsssss...",
        "..sSSwssssgsss..",
        ".sSSsssbssssssa.",
        ".sSssssssssgssa.",
        "ssgsssaaaassssao",
        "ssssska...asbsao",
        "sbssaa....asssao",
        "sssssa....assaao",
        "sssgsaaaaaassaao",
        ".sssssssssssgao.",
        ".aassbssgsssaao.",
        "..aaasssssaaao..",
        "...oaaaaaaaoo...",
        ".....oooooo.....",
    ],
    "csharp": [
        ".RRwwwwwwwwwwRR.",
        "RrrRwwwwwwwwRrrR",
        "RrrRwwwwwwwwRrrR",
        ".RRwwwwwwwwwwRR.",
        "...wwvwwwvwww...",
        "...wwvwwwvwww...",
        "...vvvvvvvvvw...",
        "...wwvwwwvwww...",
        "...vvvvvvvvvw...",
        "...wwvwwwvwww...",
        "...wwvwwwvwww...",
        ".RRxxxxxxxxxxRR.",
        "RrrRxxxxxxxxRrrR",
        "RrrRxxxxxxxxRrrR",
        ".RR..........RR.",
    ],
    "luau": [
        ".....BBBBB......",
        "...BBBBBB....w..",
        "..BBwBB.....www.",
        ".BBwBB.......w..",
        ".BBBB...........",
        "BBBBb.......g...",
        "BBBBb...........",
        "BBbBb...........",
        "BBBBbb........w.",
        "BBBBBbb.......b.",
        ".BBBBBbbb...bbb.",
        ".bBBbBBBbbbbbb..",
        "..bBBBBBBBbbb...",
        "...bbBBBBbbb....",
        ".....bbbbb......",
    ],
    "git": [
        ".llllllllllll...",
        ".ldwwwwwwwkdll..",
        ".ldwwwwwwwkdlll.",
        ".ldwwwwwwwkdlll.",
        ".ldwwwwwwwwdlll.",
        ".lldddddddddlll.",
        ".llllllllllllll.",
        ".lwwwwwwwwwwwwl.",
        ".lwccccccccccwl.",
        ".lwwwwwwwwwwwwl.",
        ".lwzzzzzzzzwwwl.",
        ".lwwwwwwwwwwwwl.",
        ".lwzzzzzwwwwwwl.",
        ".lwwwwwwwwwwwwl.",
        ".dddddddddddddd.",
    ],
}

GATO = [
    "..a.........a....",
    "..aa.......aa....",
    "..asa.....asa....",
    "..aaaaaaaaaaa....",
    "..aoaaoaoaaoa....",
    "..aaaaaaaaaaa....",
    "..aggaaaaagga....",
    "..agkaaaaakga....",
    "..wwaawswaaww....",
    "..awwwwkwwwwa....",
    "...aaaaaaaaa...oa",
    "...aawwwwwaa...aa",
    "..aaawwwwwaaa..ao",
    "..aoawwwwwaoa.aa.",
    "..aaaawwwaaaaaa..",
    "..wwwaaaaawwwa...",
]
PERGAMINHO = [
    ".wwwwwwww.", "wxwwwwwwwx", ".xwvvvvvw.", "..wwwwwww.", "..wvvvvvw.",
    "..wwwwwww.", "..wvvvwcc.", "..wwwwwcc.", "xwwwwwwwwx", ".xxxxxxxx.",
]
TOCHA = ["rRr", "qRq", ".r.", ".r.", ".q."]
CHAMA = [
    ["..g..", ".gg..", ".gGg.", "ccGgc", ".cgc."],
    ["..g..", "..gg.", ".gGg.", "cgGcc", ".cgc."],
]
