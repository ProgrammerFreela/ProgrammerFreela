"""Janelas de terminal da p11 "Terminal Bento" (vindas da p02 "Sessao de Terminal").

Mesmo acabamento de cartao do bloco bento (bento.py): raio, relevo, luz de canto, aresta de topo,
margem e escala. Desktop: viewBox 960 exibido a 96% (igual as faixas "Como trabalho" e "Ano em
relevo"); celular: viewBox 384. Assim a borda das janelas cai exatamente na borda dos ladrilhos.
"""
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageOps, ImageFilter

import bento as B

AQUI = Path(__file__).resolve().parent
AVATAR = AQUI / "avatar.jpg"
MONO = B.MONO


def cores(tema):
    t = B.TEMAS[tema]
    return {
        "t1": t["txt"], "t2": t["txt2"], "t3": t["rot"],
        "t4": "#5A5A57" if tema == "escuro" else "#B0B0AA",
        "lima": t["acento"], "poco": t["poco"],
        "faixa": "rgba(255,255,255,0.022)" if tema == "escuro" else "rgba(0,0,0,0.022)",
        "risco": ("#000", .5, "#fff", .04) if tema == "escuro" else ("#000", .07, "#fff", .95),
        "trilho": "rgba(255,255,255,0.06)" if tema == "escuro" else "rgba(0,0,0,0.07)",
    }


class Janela:
    def __init__(self, tema, tela, comando, altura_corpo):
        self.tema, self.tela = tema, tela
        self.t, self.e = B.TEMAS[tema], B.ESCALAS[tela]
        self.mob = tela == "cel"
        self.c = cores(tema)
        self.W = 384 if self.mob else 960
        self.m = self.e["m"]
        self.barra = 34 if self.mob else 50
        self.pad = 16 if self.mob else 36
        self.x0 = self.m + self.pad
        self.y0 = self.m + self.barra + (18 if self.mob else 32)
        self.larg = self.W - 2 * self.x0
        self.H = round(self.y0 + altura_corpo + (20 if self.mob else 34) + self.m)
        self.comando = comando
        self.css = ".pre{white-space:pre}\n"
        self.defs = ""

    def documento(self, titulo, desc, corpo):
        W, H, m, b, c = self.W, self.H, self.m, self.barra, self.c
        w, h = W - 2 * m, H - 2 * m
        partes = [B.cartao(m, m, w, h, self.t, self.e)]
        r1, o1, r2, o2 = c["risco"]
        partes.append(f"""
<g clip-path="url(#recorte)"><rect x="{m}" y="{m}" width="{w}" height="{b}" fill="{c['faixa']}"/></g>
<line x1="{m}" x2="{W - m}" y1="{m + b}" y2="{m + b}" stroke="{r1}" stroke-opacity="{o1}"/>
<line x1="{m}" x2="{W - m}" y1="{m + b + 1}" y2="{m + b + 1}" stroke="{r2}" stroke-opacity="{o2}"/>""")
        rb, passo, bx = (4.6, 15, m + 17) if self.mob else (6.5, 22, m + 27)
        for k in range(3):
            partes.append(f'<circle cx="{bx + k * passo}" cy="{m + b / 2}" r="{rb}" fill="{c["poco"]}" filter="url(#poco)"/>')
        if self.mob:
            partes.append(f'<text x="{W - m - 14}" y="{m + b / 2 + 4.3:.1f}" class="m" font-size="12" fill="{c["t2"]}" text-anchor="end">'
                          f'<tspan fill="{c["t3"]}">~$</tspan> {escape(self.comando)}</text>')
        else:
            partes.append(f'<text x="{W / 2}" y="{m + b / 2 + 5.6:.1f}" class="m" font-size="15" fill="{c["t2"]}" text-anchor="middle">'
                          f'<tspan fill="{c["t3"]}">yago@rio:~$</tspan> {escape(self.comando)}</text>')
        partes.append(corpo)
        return B.documento(W, H, titulo, desc, B.defs_base(self.t, self.e) + self.defs, "\n".join(partes), self.css)


def digitado(x, y, segmentos, fs, cw, t0, vel):
    """Cada caractere e um <text> na grade mono (alinha em qualquer fonte), revelado em sequencia."""
    out, i, t = [], 0, t0
    for txt, cor, neg in segmentos:
        for ch in txt:
            if ch != " ":
                out.append(f'<text x="{x + i * cw:.1f}" y="{y:.1f}" class="m ch" font-size="{fs}" font-weight="{700 if neg else 400}" '
                           f'fill="{cor}" style="animation-delay:{t:.3f}s">{escape(ch)}</text>')
            i += 1
            t += vel
    return "".join(out), t, i


# ---------------------------------------------------------------- wordmark

YAGO = [
    "██╗   ██╗ █████╗  ██████╗  ██████╗ ",
    "╚██╗ ██╔╝██╔══██╗██╔════╝ ██╔═══██╗",
    " ╚████╔╝ ███████║██║  ███╗██║   ██║",
    "  ╚██╔╝  ██╔══██║██║   ██║██║   ██║",
    "   ██║   ██║  ██║╚██████╔╝╚██████╔╝",
    "   ╚═╝   ╚═╝  ╚═╝ ╚═════╝  ╚═════╝ ",
]


def caixa(ch, x, y, w, h, d):
    cx, cy = x + w / 2, y + h / 2
    f = lambda v: f"{v:.2f}"
    if ch == "═":
        return f"M{f(x)} {f(cy - d)}H{f(x + w)}M{f(x)} {f(cy + d)}H{f(x + w)}"
    if ch == "║":
        return f"M{f(cx - d)} {f(y)}V{f(y + h)}M{f(cx + d)} {f(y)}V{f(y + h)}"
    if ch == "╗":
        return f"M{f(x)} {f(cy - d)}H{f(cx + d)}V{f(y + h)}M{f(x)} {f(cy + d)}H{f(cx - d)}V{f(y + h)}"
    if ch == "╔":
        return f"M{f(x + w)} {f(cy - d)}H{f(cx - d)}V{f(y + h)}M{f(x + w)} {f(cy + d)}H{f(cx + d)}V{f(y + h)}"
    if ch == "╚":
        return f"M{f(cx - d)} {f(y)}V{f(cy + d)}H{f(x + w)}M{f(cx + d)} {f(y)}V{f(cy - d)}H{f(x + w)}"
    if ch == "╝":
        return f"M{f(cx + d)} {f(y)}V{f(cy + d)}H{f(x)}M{f(cx - d)} {f(y)}V{f(cy - d)}H{f(x)}"
    return ""


def wordmark(tema, tela):
    mob = tela == "cel"
    cols = len(YAGO[0])
    cw, chh = (9.4, 17) if mob else (21, 36)
    art_w, art_h = cols * cw, len(YAGO) * chh
    j = Janela(tema, tela, "./wordmark.sh --name", art_h - chh / 2 + (6 if mob else 10))
    c = j.c
    ax = (j.W - art_w) / 2
    ay = j.y0 - (4 if mob else 6)
    d, sw = (1.6, 1.0) if mob else (3.4, 1.8)
    blocos, linhas = [], []
    for r, linha in enumerate(YAGO):
        k = 0
        while k < cols:
            ch = linha[k]
            if ch == "█":
                k2 = k
                while k2 < cols and linha[k2] == "█":
                    k2 += 1
                blocos.append(f'<rect x="{ax + k * cw:.2f}" y="{ay + r * chh:.2f}" width="{(k2 - k) * cw:.2f}" height="{chh - (1 if mob else 2):.2f}"/>')
                k = k2
                continue
            if ch != " ":
                linhas.append(caixa(ch, ax + k * cw, ay + r * chh, cw, chh, d))
            k += 1
    if tema == "escuro":
        face = ("#F4F4F2", "#CFCFCC")
        feixe = [(0, c["lima"], 0), (.45, "#F6FFE0", 0), (.5, "#F6FFE0", .85), (.55, c["lima"], .35), (1, c["lima"], 0)]
    else:
        face = ("#2C2C2A", "#151515")
        feixe = [(0, c["lima"], 0), (.42, c["lima"], 0), (.5, "#7FB82A", .95), (.58, c["lima"], .55), (1, c["lima"], 0)]
    stops = "".join(f'<stop offset="{o}" stop-color="{cor}" stop-opacity="{op}"/>' for o, cor, op in feixe)
    j.defs += f"""
<clipPath id="face">{''.join(blocos)}</clipPath>
<linearGradient id="feixe" x1="0" y1="0" x2="1" y2="0">{stops}</linearGradient>
<linearGradient id="rosto" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{face[0]}"/><stop offset="1" stop-color="{face[1]}"/></linearGradient>"""
    fw = art_w * .5
    j.css += (f".feixe{{animation:feixe 9s cubic-bezier(.45,0,.25,1) 1.2s infinite;transform:translateX(-{fw + 40:.0f}px)}}\n"
              f"@keyframes feixe{{0%{{transform:translateX(-{fw + 40:.0f}px)}}38%{{transform:translateX({art_w + 40:.0f}px)}}100%{{transform:translateX({art_w + 40:.0f}px)}}}}\n")
    corpo = f"""
<path d="{''.join(linhas)}" fill="none" stroke="{c['t4']}" stroke-width="{sw}" stroke-linecap="square"/>
<g fill="url(#rosto)">{''.join(blocos)}</g>
<g clip-path="url(#face)"><rect class="feixe" x="{ax:.1f}" y="{ay - 10:.1f}" width="{fw:.0f}" height="{art_h + 20:.0f}" fill="url(#feixe)" transform="skewX(-18)"/></g>"""
    return j.documento("YAGO em ASCII 3D", "Janela de terminal com YAGO em letras de bloco no estilo ANSI Shadow, "
                       "sombra em linhas duplas e um brilho lima que passa devagar.", corpo)


# ---------------------------------------------------------------- whoami

def whoami(tema, tela):
    mob = tela == "cel"
    c = cores(tema)
    fs = 16 if mob else 23
    cw = fs * .6
    lh = 29 if mob else 41
    orbit = [("construindo o ", c["t1"], False), ("Orbit", c["lima"], True), (" agora", c["t1"], False)]
    if mob:
        linhas = [[("yago", c["t1"], True), (" · ProgrammerFreela", c["t2"], False)],
                  [("desenvolvedor freelancer", c["t1"], False)], [("full stack", c["t1"], False)],
                  [("IA e agentes, web 3D,", c["t2"], False)], [("apps e design systems", c["t2"], False)],
                  [("Rio de Janeiro, BR", c["t2"], False)], orbit]
    else:
        linhas = [[("yago", c["t1"], True), (" · ProgrammerFreela", c["t2"], False)],
                  [("desenvolvedor freelancer full stack", c["t1"], False)],
                  [("IA e agentes, web 3D, apps e design systems", c["t2"], False)],
                  [("Rio de Janeiro, BR", c["t2"], False)], orbit]
    j = Janela(tema, tela, "whoami", len(linhas) * lh - (lh - fs) + 4)
    j.css += """.ch{animation:tp .01s linear both}
@keyframes tp{from{opacity:0}to{opacity:1}}
.cur{opacity:0}
.blink{animation:blink 1.1s ease-in-out infinite alternate}
@keyframes blink{from{opacity:1}to{opacity:.12}}
.fim{animation:tp .01s linear both}
"""
    vel, t = 0.034, 0.7
    corpo, ch_h = "", fs * 1.15
    ultimo = None
    for n, segs in enumerate(linhas):
        y = j.y0 + fs + n * lh
        svg, t_fim, nchar = digitado(j.x0, y, segs, fs, cw, t, vel)
        corpo += "\n" + svg
        dur = t_fim - t
        j.css += (f"@keyframes cm{n}{{from{{transform:translateX(0)}}to{{transform:translateX({nchar * cw:.1f}px)}}}}\n"
                  f"@keyframes cv{n}{{from{{opacity:1}}to{{opacity:1}}}}\n"
                  f".c{n}{{animation:cm{n} {dur:.3f}s steps({nchar},end) {t:.3f}s 1 forwards,cv{n} {dur + .12:.3f}s linear {t:.3f}s 1}}\n")
        corpo += f'\n<rect class="cur c{n}" x="{j.x0:.1f}" y="{y - fs * .88:.1f}" width="{cw * .9:.1f}" height="{ch_h:.1f}" rx="1.5" fill="{c["lima"]}"/>'
        ultimo = (y, nchar, t_fim)
        t = t_fim + 0.32
    y, nchar, t_fim = ultimo
    corpo += (f'\n<g class="blink"><rect class="fim" style="animation-delay:{t_fim:.3f}s" x="{j.x0 + (nchar + 1) * cw:.1f}" '
              f'y="{y - fs * .88:.1f}" width="{cw * .9:.1f}" height="{ch_h:.1f}" rx="1.5" fill="{c["lima"]}"/></g>')
    return j.documento("whoami", "Saída do whoami digitada linha a linha: Yago, desenvolvedor freelancer full stack; "
                       "IA e agentes, web 3D, apps e design systems; Rio de Janeiro; construindo o Orbit agora.", corpo)


# ---------------------------------------------------------------- profile-scan

RAMPA = " .,:-=+*oxX#%@"


def retrato(cols, aspecto, tinta):
    """Avatar com realce de contraste local. tinta=False: claro vira caractere denso (tema escuro).
    tinta=True: escuro vira caractere denso, como desenho a lapis no papel (tema claro)."""
    img = Image.open(AVATAR).convert("L").crop((22, 30, 352, 360))   # sem a marca d'agua do canto
    img = ImageOps.autocontrast(img, cutoff=1)
    rows = round(cols * aspecto)
    W2, H2 = cols * 4, rows * 4
    g = img.resize((W2, H2), Image.LANCZOS)
    b = g.filter(ImageFilter.GaussianBlur(11))
    pa, pb = g.load(), b.load()
    out = Image.new("L", (W2, H2))
    po = out.load()
    for y in range(H2):
        for x in range(W2):
            a, bb = pa[x, y] / 255, pb[x, y] / 255
            v = a * .28 + (0.5 + (a - bb) * 2.4) * .72 * (a ** .35)
            po[x, y] = int(max(0.0, min(1.0, v)) ** 1.25 * 255)
    px = out.resize((cols, rows), Image.LANCZOS).load()
    grade = []
    for r in range(rows):
        linha = []
        for k in range(cols):
            v = px[k, r] / 255
            dx, dy = (k + .5) / cols - .5, (r + .5) / rows - .5
            dist = (dx * dx / .25 + dy * dy / .27) ** .5
            if tinta:
                f = max(0.0, min(1.0, 1.4 - dist * 1.15))
                linha.append(min(1.0, (1 - v) ** 1.9 * f * 1.12))
            else:
                linha.append(v * max(0.0, min(1.0, 1.35 - dist * .95)))
        grade.append(linha)
    return grade


def profile_scan(tema, tela, dados):
    mob = tela == "cel"
    c = cores(tema)
    tinta = tema == "claro"
    j0 = Janela(tema, tela, "./profile-scan --live", 10)
    gap = 14 if mob else 20
    if mob:
        pw, cols = j0.larg, 62
    else:
        pw, cols = 448, 76
    iw = pw - (24 if mob else 28)
    cw = iw / cols
    fs_p = cw / .6
    chh = cw * 1.86
    grade = retrato(cols, cw / chh, tinta)
    vals = sorted(v for ln in grade for v in ln if int(v * len(RAMPA)) > 0)
    q = lambda f: vals[min(len(vals) - 1, int(f * len(vals)))]
    if tinta:
        faixas = [(q(.86), "#151515"), (q(.66), "#2E2E2B"), (q(.44), "#4A4A45"), (q(.24), "#6E6E68"), (0, "#94948E")]
    else:
        faixas = [(q(.97), c["lima"]), (q(.82), c["t1"]), (q(.6), "#B4B4B1"), (q(.36), c["t2"]), (q(.16), "#6E6E6B"), (0, "#454543")]

    def cor(v):
        for lim, cc in faixas:
            if v >= lim:
                return cc
        return faixas[-1][1]
    rows = len(grade)
    ph = 34 + rows * chh + 16
    info_fs = 15.5 if mob else 19.5
    info_lh = 28 if mob else 35
    info = [
        ("usuário", "ProgrammerFreela"), ("local", "Rio de Janeiro, BR"), ("foco", "IA, web 3D, apps"),
        ("stack", "TypeScript 65,5%"), ("uptime", "desde 03/2025"),
        ("contrib", f"{B.br(dados['contribuicoes_ano'])} no ano"), ("commits", B.br(dados["commits_projetos"])),
        ("repos", f"{dados['repos_total']} ({dados['repos_privados']} privados)"),
    ]
    ih = 34 + len(info) * info_lh + 62
    corpo_h = ph + gap + ih if mob else ph
    j = Janela(tema, tela, "./profile-scan --live", corpo_h)
    px0, py0 = j.x0, j.y0
    if mob:
        ix0, iy0, iw2 = j.x0, py0 + ph + gap, j.larg
    else:
        ix0, iy0, iw2, ih = j.x0 + pw + gap, py0, j.larg - pw - gap, ph
    rx = 8 if mob else 12
    j.defs += f"""
<linearGradient id="varre" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c['lima']}" stop-opacity="0"/><stop offset=".7" stop-color="{c['lima']}" stop-opacity=".16"/><stop offset="1" stop-color="{c['lima']}" stop-opacity=".55"/></linearGradient>
<clipPath id="pret"><rect x="{px0 + 3}" y="{py0 + 30}" width="{pw - 6}" height="{ph - 33}"/></clipPath>"""

    def painel(x, y, w, h, rot):
        return (f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{c["poco"]}" filter="url(#poco)"/>'
                + B.rotulo(x + (12 if mob else 16), y + (21 if mob else 24), rot, j.t, 10.5 if mob else 12.5))
    corpo = painel(px0, py0, pw, ph, "RETRATO.ASC") + painel(ix0, iy0, iw2, ih, "SISTEMA.INFO")
    ax, ay = px0 + (pw - iw) / 2, py0 + 34
    txt = []
    for r, linha in enumerate(grade):
        y = ay + r * chh + chh * .78
        runs, k = [], 0
        while k < cols:
            v = linha[k]
            if int(v * len(RAMPA)) == 0:
                k += 1
                continue
            cc, k0, s = cor(v), k, ""
            while k < cols:
                i2 = min(len(RAMPA) - 1, int(linha[k] * len(RAMPA)))
                if i2 == 0 or cor(linha[k]) != cc:
                    break
                s += RAMPA[i2]
                k += 1
            runs.append(f'<tspan x="{ax + k0 * cw:.1f}" fill="{cc}">{escape(s)}</tspan>')
        if runs:
            txt.append(f'<text y="{y:.1f}" class="m pre" font-size="{fs_p:.2f}">{"".join(runs)}</text>')
    dur = 3.6
    j.css += f""".cobre{{transform:translateY({ph + 60:.0f}px);animation:cobre {dur}s cubic-bezier(.4,0,.3,1) .5s both}}
@keyframes cobre{{0%{{transform:translateY(0)}}88%{{transform:translateY({ph:.0f}px)}}100%{{transform:translateY({ph + 60:.0f}px)}}}}
.ronda{{opacity:0;animation:ronda 9s ease-in-out {dur + 2.5:.1f}s infinite}}
@keyframes ronda{{0%{{opacity:0;transform:translateY(0)}}8%{{opacity:.7}}40%{{opacity:.7;transform:translateY({ph - 30:.0f}px)}}46%{{opacity:0;transform:translateY({ph - 30:.0f}px)}}100%{{opacity:0;transform:translateY({ph - 30:.0f}px)}}}}
.lin{{animation:lin .5s ease-out both}}
@keyframes lin{{from{{opacity:0;transform:translateX(-6px)}}to{{opacity:1;transform:translateX(0)}}}}
.barra{{transform-box:fill-box;transform-origin:left center;animation:barra {dur}s cubic-bezier(.4,0,.3,1) .5s both}}
@keyframes barra{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
"""
    corpo += f"""
<g>{''.join(txt)}</g>
<g clip-path="url(#pret)">
  <g class="cobre">
    <rect x="{px0}" y="{py0 + 30}" width="{pw}" height="{ph}" fill="{c['poco']}"/>
    <rect x="{px0}" y="{py0 + 30 - 46}" width="{pw}" height="46" fill="url(#varre)"/>
    <rect x="{px0}" y="{py0 + 29}" width="{pw}" height="1.6" fill="{c['lima']}" opacity=".9"/>
  </g>
  <g class="ronda"><rect x="{px0}" y="{py0}" width="{pw}" height="30" fill="url(#varre)" opacity=".5"/><rect x="{px0}" y="{py0 + 29}" width="{pw}" height="1" fill="{c['lima']}" opacity=".5"/></g>
</g>"""
    kx = ix0 + (14 if mob else 18)
    vx = kx + 8.6 * info_fs * .6
    for n, (k, v) in enumerate(info):
        y = iy0 + 34 + info_fs + n * info_lh
        corpo += (f'\n<g class="lin" style="animation-delay:{.7 + n * (dur - .4) / len(info):.2f}s">'
                  f'<text x="{kx}" y="{y:.1f}" class="m" font-size="{info_fs}" fill="{c["t2"]}">{escape(k)}</text>'
                  f'<text x="{vx:.1f}" y="{y:.1f}" class="m" font-size="{info_fs}" fill="{c["t1"]}">{escape(v)}</text></g>')
    by = iy0 + ih - (26 if mob else 32)
    bw = iw2 - 2 * (kx - ix0)
    corpo += f"""
{B.rotulo(kx, by - 12, "VARREDURA", j.t, 10.5 if mob else 12.5)}
<text x="{kx + bw:.1f}" y="{by - 12}" text-anchor="end" class="m" font-weight="700" font-size="{11 if mob else 13}" fill="{c['lima']}">100%</text>
<rect x="{kx}" y="{by}" width="{bw:.1f}" height="6" rx="3" fill="{c['trilho']}"/>
<rect class="barra" x="{kx}" y="{by}" width="{bw:.1f}" height="6" rx="3" fill="{c['lima']}"/>"""
    return j.documento("Profile scan: retrato ASCII e ficha",
                       "Retrato do Yago em ASCII revelado por uma linha de varredura, ao lado da ficha: ProgrammerFreela, "
                       f"Rio de Janeiro, IA, web 3D e apps, TypeScript 65,5%, desde 03/2025, {B.br(dados['contribuicoes_ano'])} contribuições, "
                       f"{B.br(dados['commits_projetos'])} commits.", corpo)


# ---------------------------------------------------------------- ls -la ~/projetos

PROJETOS = [
    ("orbit/", "416", "nov 26", "App iOS de agentes de IA 24h na nuvem"),
    ("devicelab-terminal/", "384", "nov 20", "Veja seu app como cada aparelho o mostra"),
    ("nihongo/", "448", "nov 08", "Atlas de app de japonês + design system"),
    ("web-3d/", "352", "out 29", "Loja 3D com scroll cinematográfico"),
    ("metric-flow/", "320", "out 14", "Dashboard de vendas neomórfico"),
    ("pirilampo/", "288", "set 30", "Arcade de arena no navegador"),
]


def quebra(texto, n):
    linhas, atual = [], ""
    for pal in texto.split():
        if atual and len(atual) + 1 + len(pal) > n:
            linhas.append(atual)
            atual = pal
        else:
            atual = (atual + " " + pal).strip()
    linhas.append(atual)
    return linhas


def projetos(tema, tela):
    mob = tela == "cel"
    c = cores(tema)
    fs = 16 if mob else 19.5
    cw = fs * .6
    lh = 25 if mob else 29
    ind = 4 if mob else 25
    sep = 12 if mob else 14
    j0 = Janela(tema, tela, "ls -la ~/projetos", 10)
    maxc = int((j0.larg - (ind - 1) * cw) / cw)
    blocos = [(it, quebra(it[3], maxc)) for it in PROJETOS]
    altura = fs + 20 + sum((1 + len(ls)) * lh + sep for _, ls in blocos) - sep - (lh - fs)
    j = Janela(tema, tela, "ls -la ~/projetos", altura)
    j.css += """.it{animation:it .45s ease-out both}
@keyframes it{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:translateY(0)}}
"""
    X, Y = j.x0, j.y0 + fs
    corpo = (f'<text x="{X}" y="{Y}" class="m" font-size="{fs}" fill="{c["t3"]}">total {len(PROJETOS)}  '
             f'<tspan fill="{c["t4"]}">· todos privados</tspan></text>')
    y = Y + 20 + fs
    for n, ((nome, tam, data, desc), linhas) in enumerate(blocos):
        if mob:
            l1 = f'<tspan fill="{c["t3"]}">drwx------</tspan>  <tspan fill="{c["lima"]}" font-weight="700">{escape(nome)}</tspan>'
        else:
            l1 = (f'<tspan fill="{c["t3"]}">drwx------</tspan>  <tspan fill="{c["t3"]}">{tam}</tspan>  '
                  f'<tspan fill="{c["t2"]}">{data}</tspan>  <tspan fill="{c["lima"]}" font-weight="700">{escape(nome)}</tspan>')
        corpo += (f'\n<g class="it" style="animation-delay:{.35 + n * .16:.2f}s">'
                  f'<text x="{X}" y="{y}" class="m pre" font-size="{fs}">{l1}</text>'
                  f'<text x="{X + (ind - 3) * cw:.1f}" y="{y + lh}" class="m" font-size="{fs}" fill="{c["t4"]}">└</text>')
        for k, ln in enumerate(linhas):
            corpo += f'<text x="{X + (ind - 1) * cw:.1f}" y="{y + (k + 1) * lh}" class="m" font-size="{fs}" fill="{c["t2"]}">{escape(ln)}</text>'
        corpo += "</g>"
        y += (1 + len(linhas)) * lh + sep
    return j.documento("ls -la ~/projetos", "Listagem dos 6 projetos privados: orbit, devicelab-terminal, nihongo, web-3d, "
                       "metric-flow e pirilampo, cada um com uma linha de descrição.", corpo)


# ---------------------------------------------------------------- prompt final

def prompt(tema, tela):
    mob = tela == "cel"
    c = cores(tema)
    fs = 16 if mob else 21
    cw = fs * .6
    opcoes = ["github", "portfolio", "contato", "orçamento"]
    filas = [opcoes[:2], opcoes[2:]] if mob else [opcoes]
    fl = fs + (22 if mob else 26)
    altura = fs + (24 if mob else 30) + len(filas) * fl + (fs - 4)
    j = Janela(tema, tela, "_", altura)
    X, Y = j.x0, j.y0 + fs
    P = 12.0
    j.css += """.blink{animation:blink 1.1s ease-in-out infinite alternate}
@keyframes blink{from{opacity:1}to{opacity:.12}}
"""
    corpo = (f'<text x="{X}" y="{Y}" class="m pre" font-size="{fs}"><tspan fill="{c["lima"]}" font-weight="700">yago@rio:~$</tspan>'
             f'<tspan fill="{c["t1"]}"> open </tspan></text>'
             f'<rect class="blink" x="{X + 17 * cw:.1f}" y="{Y - fs * .88:.1f}" width="{cw * .9:.1f}" height="{fs * 1.15:.1f}" rx="1.5" fill="{c["lima"]}"/>')
    n = 0
    y2 = Y + fs + (24 if mob else 30)
    for fila in filas:
        x = X + cw
        for op in fila:
            w = (len(op) + 2) * cw
            a, b = n * P / 4, (n + 1) * P / 4
            ini = 1 if n == 0 else 0
            kf = (f"0%{{opacity:{ini}}}{B.fmt(max(a - .25, 0) / P * 100)}%{{opacity:{ini}}}{B.fmt((a + .05) / P * 100)}%{{opacity:1}}"
                  f"{B.fmt((b - .25) / P * 100)}%{{opacity:1}}{B.fmt((b + .05) / P * 100)}%{{opacity:0}}"
                  f"{B.fmt((P - .3) / P * 100)}%{{opacity:0}}100%{{opacity:{ini}}}")
            j.css += f"@keyframes o{n}{{{kf}}}\n.o{n}{{opacity:{ini};animation:o{n} {P}s ease-in-out infinite}}\n"
            corpo += (f'\n<rect class="o{n}" x="{x:.1f}" y="{y2 - fs * .95:.1f}" width="{w:.1f}" height="{fs * 1.4:.1f}" rx="{6 if not mob else 5}" '
                      f'fill="{c["lima"]}" fill-opacity=".13" stroke="{c["lima"]}" stroke-opacity=".5"/>'
                      f'<text x="{x + cw:.1f}" y="{y2}" class="m" font-size="{fs}" fill="{c["t1"]}">{op}</text>')
            x += w + 2 * cw
            n += 1
        y2 += fl
    corpo += f'\n<text x="{X}" y="{y2 - fl + fs + (18 if mob else 22)}" class="m" font-size="{fs - 4}" fill="{c["t3"]}">{"os links estão logo abaixo" if mob else "tab escolhe · os links estão logo abaixo"}</text>'
    return j.documento("Prompt final", "Prompt yago@rio com cursor piscando e as opções github, portfolio, contato e orçamento.", corpo)


def janelas(tema, tela, dados):
    return {
        "wordmark": wordmark(tema, tela),
        "whoami": whoami(tema, tela),
        "profile-scan": profile_scan(tema, tela, dados),
        "projetos": projetos(tema, tela),
        "prompt": prompt(tema, tela),
    }
