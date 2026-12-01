#!/usr/bin/env python3
"""Bloco bento da p11 "Terminal Bento" (copiado da p06 "Carbono Bento", sem mudar o desenho).
O gerar.py desta pasta importa este modulo; as janelas de terminal ficam em terminal.py.

Gerador original dos SVGs da proposta 06, "Carbono Bento".

Cada ladrilho da grade bento sai em 4 variantes:
  <peca>.svg           desktop, tema escuro (carbono #151515)
  <peca>-claro.svg     desktop, tema claro (porcelana #F5F5F3)
  <peca>-cel.svg       celular, tema escuro
  <peca>-cel-claro.svg celular, tema claro

Escala comum: no desktop a faixa de 96% tem 960 unidades (64% = 640, 32% = 320);
no celular a faixa tem 384 unidades (64% = 256, 32% = 128). Assim todos os
ladrilhos de uma mesma largura de tela ficam na mesma escala e os vaos batem.

Uso:
  python3 gerar.py                      gera tudo
  python3 gerar.py --so agenda          so as luzes de vaga (para o agenda.yml)
  python3 gerar.py --so ano             so o calendario (para a Action diaria)
  python3 gerar.py --dados outro.json   usa outro arquivo de dados
"""
import argparse
import datetime as dt
import json
from pathlib import Path
from xml.sax.saxutils import escape

AQUI = Path(__file__).resolve().parent
ASSETS = AQUI.parent / "assets"
DADOS_PADRAO = AQUI / "dados.json"
AGENDA_PADRAO = AQUI / "agenda.json"

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

TEMAS = {
    "escuro": {
        "card": "#151515", "txt": "#EDEDEB", "txt2": "#A6A6A3", "rot": "#7E7E7B",
        "acento": "#C8F25A", "acento_txt": "#151515", "poco": "#101010",
        "aresta_topo": "rgba(255,255,255,0.11)", "aresta_base": "rgba(255,255,255,0.03)",
        "luz_canto": 0.045, "sombra": 0.6, "luz": 0.035,
        "poco_sombra": 0.85, "poco_luz": 0.06,
        "sal_sombra": 0.7, "sal_luz": 0.09,
        "lampada": "#DCDCD9", "brilho_lampada": 0.22,
        "sulco": "#0B0B0B", "sulco_luz": "rgba(255,255,255,0.06)",
        # calendario: nivel 0 cavado, 1 a 3 em carbono crescente, 4 em lima
        "cal": [("#0C0C0C", "#141414"), ("#2B2B2B", "#232323"), ("#3E3E3E", "#333333"),
                ("#5E5E5E", "#4E4E4E"), ("#D9F78A", "#C8F25A")],
        "cal_sombra": 0.75, "cal_luz": 0.08,
        "icone": "#CFCFCC", "icone2": "#6E6E6B", "face1": "#9C9C99", "face2": "#5F5F5C", "face3": "#3B3B39",
        "anel": "rgba(255,255,255,0.035)", "anel_escuro": "rgba(0,0,0,0.45)",
    },
    "claro": {
        "card": "#F5F5F3", "txt": "#151515", "txt2": "#55554F", "rot": "#7A7A74",
        "acento": "#4D7C0F", "acento_txt": "#F7F7F2", "poco": "#EAEAE6",
        "aresta_topo": "rgba(255,255,255,1)", "aresta_base": "rgba(0,0,0,0.06)",
        "luz_canto": 0.55, "sombra": 0.12, "luz": 0.9,
        "poco_sombra": 0.16, "poco_luz": 0.95,
        "sal_sombra": 0.2, "sal_luz": 0.95,
        "lampada": "#151515", "brilho_lampada": 0.0,
        "sulco": "#DADAD5", "sulco_luz": "rgba(255,255,255,0.95)",
        "cal": [("#E4E4E0", "#ECECE8"), ("#D3D3CD", "#C9C9C2"), ("#B3B3AC", "#A6A69F"),
                ("#85857E", "#77776F"), ("#5C9216", "#4D7C0F")],
        "cal_sombra": 0.22, "cal_luz": 0.95,
        "icone": "#3A3A37", "icone2": "#A3A39D", "face1": "#FFFFFF", "face2": "#E3E3DF", "face3": "#CFCFCA",
        "anel": "rgba(255,255,255,0.9)", "anel_escuro": "rgba(0,0,0,0.05)",
    },
}

# medidas por largura de tela
ESCALAS = {
    "desk": {"faixa": 960, "m": 13, "rx": 20, "k": 1.0},
    "cel": {"faixa": 384, "m": 7, "rx": 13, "k": 0.55},
}

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
MESES_LONGOS = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
                "agosto", "setembro", "outubro", "novembro", "dezembro"]


def br(n):
    """Numero no formato brasileiro: 2411 -> 2.411."""
    return f"{n:,}".replace(",", ".")


def fmt(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------- base comum

def defs_base(t, e):
    k = e["k"]
    return f"""
<filter id="relevo" x="-15%" y="-15%" width="130%" height="130%" color-interpolation-filters="sRGB">
  <feGaussianBlur in="SourceAlpha" stdDeviation="{fmt(5*k)}" result="a"/>
  <feOffset in="a" dx="{fmt(4*k)}" dy="{fmt(5*k)}" result="a2"/>
  <feFlood flood-color="#000" flood-opacity="{t['sombra']}"/>
  <feComposite in2="a2" operator="in" result="sombra"/>
  <feGaussianBlur in="SourceAlpha" stdDeviation="{fmt(7*k)}" result="b"/>
  <feOffset in="b" dx="{fmt(-3*k)}" dy="{fmt(-3*k)}" result="b2"/>
  <feFlood flood-color="#fff" flood-opacity="{t['luz']}"/>
  <feComposite in2="b2" operator="in" result="luz"/>
  <feMerge><feMergeNode in="luz"/><feMergeNode in="sombra"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="poco" x="-20%" y="-20%" width="140%" height="140%" color-interpolation-filters="sRGB">
  <feComponentTransfer in="SourceAlpha" result="inv"><feFuncA type="table" tableValues="1 0"/></feComponentTransfer>
  <feGaussianBlur in="inv" stdDeviation="{fmt(2.6*k)}" result="ib"/>
  <feOffset in="ib" dx="{fmt(2*k)}" dy="{fmt(2.6*k)}" result="io"/>
  <feFlood flood-color="#000" flood-opacity="{t['poco_sombra']}"/>
  <feComposite in2="io" operator="in"/>
  <feComposite in2="SourceAlpha" operator="in" result="sin"/>
  <feOffset in="ib" dx="{fmt(-1.5*k)}" dy="{fmt(-2*k)}" result="lo"/>
  <feFlood flood-color="#fff" flood-opacity="{t['poco_luz']}"/>
  <feComposite in2="lo" operator="in"/>
  <feComposite in2="SourceAlpha" operator="in" result="lin"/>
  <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="sin"/><feMergeNode in="lin"/></feMerge>
</filter>
<filter id="saliente" x="-40%" y="-40%" width="180%" height="180%" color-interpolation-filters="sRGB">
  <feGaussianBlur in="SourceAlpha" stdDeviation="{fmt(2*k)}" result="a"/>
  <feOffset in="a" dx="{fmt(1.6*k)}" dy="{fmt(2.2*k)}" result="a2"/>
  <feFlood flood-color="#000" flood-opacity="{t['sal_sombra']}"/>
  <feComposite in2="a2" operator="in" result="sombra"/>
  <feGaussianBlur in="SourceAlpha" stdDeviation="{fmt(2.6*k)}" result="b"/>
  <feOffset in="b" dx="{fmt(-1.2*k)}" dy="{fmt(-1.2*k)}" result="b2"/>
  <feFlood flood-color="#fff" flood-opacity="{t['sal_luz']}"/>
  <feComposite in2="b2" operator="in" result="luz"/>
  <feMerge><feMergeNode in="luz"/><feMergeNode in="sombra"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="halo" x="-100%" y="-100%" width="300%" height="300%">
  <feGaussianBlur stdDeviation="{fmt(4*k)}"/>
</filter>"""


def cartao(x, y, w, h, t, e):
    """Cartao em relevo: sombra difusa, luz no canto superior esquerdo e aresta de topo acesa."""
    rx = e["rx"]
    return f"""
<defs>
  <radialGradient id="luzcanto" gradientUnits="userSpaceOnUse" cx="{x}" cy="{y}" r="{fmt(max(w, h) * 0.95)}">
    <stop offset="0" stop-color="#fff" stop-opacity="{t['luz_canto']}"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="aresta" gradientUnits="userSpaceOnUse" x1="0" y1="{y}" x2="0" y2="{y + h}">
    <stop offset="0" stop-color="{t['aresta_topo']}"/>
    <stop offset="0.35" stop-color="{t['aresta_base']}"/>
    <stop offset="1" stop-color="{t['aresta_base']}"/>
  </linearGradient>
  <clipPath id="recorte"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/></clipPath>
</defs>
<g filter="url(#relevo)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{t['card']}"/></g>
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#luzcanto)"/>
<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{rx - .5}" fill="none" stroke="url(#aresta)" stroke-width="1"/>"""


def documento(w, h, titulo, desc, defs, corpo, css=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{fmt(w)}" height="{fmt(h)}" viewBox="0 0 {fmt(w)} {fmt(h)}" role="img" aria-labelledby="t d">
<title id="t">{escape(titulo)}</title>
<desc id="d">{escape(desc)}</desc>
<style>
.s{{font-family:{SANS}}}
.m{{font-family:{MONO}}}
{css}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
</style>
<defs>{defs}</defs>
{corpo}
</svg>
"""


def texto(x, y, s, cls, tam, cor, peso=400, ls=0, ancora="start", extra=""):
    ls_attr = f' letter-spacing="{fmt(ls)}"' if ls else ""
    return (f'<text x="{fmt(x)}" y="{fmt(y)}" class="{cls}" font-size="{fmt(tam)}" font-weight="{peso}" '
            f'fill="{cor}" text-anchor="{ancora}"{ls_attr}{extra}>{escape(s)}</text>')


def rotulo(x, y, s, t, tam, ancora="start"):
    """Rotulo mono pequeno em caixa-alta espacada."""
    return texto(x, y, s, "m", tam, t["rot"], 500, tam * 0.16, ancora)


# ---------------------------------------------------------------- pecas

def hero(t, e, tema, mob):
    W = 256 if mob else 640
    H = 222 if mob else 300
    m = e["m"]
    cx, cy, cw, ch = m, m, W - 2 * m, H - 2 * m
    # texto essencial e estatico: nada no hero depende de animacao para aparecer
    css = ""
    # aneis gravados no canto superior direito (relevo tonal, sem cor)
    ox, oy = cx + cw, cy
    aneis = []
    raios = (70, 112, 154, 196) if not mob else (44, 72, 100)
    for r in raios:
        aneis.append(f'<circle cx="{ox}" cy="{oy}" r="{r}" fill="none" stroke="{t["anel_escuro"]}" stroke-width="{2 if not mob else 1.4}"/>')
        aneis.append(f'<circle cx="{ox}" cy="{oy}" r="{r + (1.6 if not mob else 1.1)}" fill="none" stroke="{t["anel"]}" stroke-width="{1.2 if not mob else .9}"/>')
    corpo = [cartao(cx, cy, cw, ch, t, e), f'<g clip-path="url(#recorte)">{"".join(aneis)}</g>']
    if not mob:
        px = cx + 36
        corpo.append(f'<circle cx="{px + 4}" cy="{cy + 45}" r="4" fill="{t["acento"]}"/>')
        corpo.append(rotulo(px + 18, cy + 50, "DESENVOLVEDOR FREELANCER · FULL STACK · IA · 3D", t, 13.5))
        corpo.append(texto(px - 2, cy + 122, "Produtos digitais", "s", 47, t["txt"], 700, -1.3))
        corpo.append(texto(px - 2, cy + 174, "do rascunho ao ar.", "s", 47, t["txt"], 700, -1.3))
        corpo.append(texto(px, cy + 220, "Sou o Yago, do Rio de Janeiro. Desenho e construo", "s", 18.5, t["txt2"]))
        corpo.append(texto(px, cy + 245, "IA, web 3D e apps com acabamento de produto.", "s", 18.5, t["txt2"]))
    else:
        px = cx + 16
        corpo.append(f'<circle cx="{px + 3}" cy="{cy + 25}" r="3" fill="{t["acento"]}"/>')
        corpo.append(rotulo(px + 12, cy + 29, "FULL STACK · IA · 3D", t, 11))
        linhas = ["Produtos", "digitais do", "rascunho", "ao ar."]
        for i, s in enumerate(linhas):
            corpo.append(texto(px - 1, cy + 66 + i * 29, s, "s", 27, t["txt"], 700, -0.6))
        corpo.append(texto(px, cy + 188, "Yago · Rio de Janeiro", "s", 13.5, t["txt2"]))
    titulo = "Yago, desenvolvedor freelancer full stack: produtos digitais do rascunho ao ar."
    desc = "Ladrilho principal da grade: IA, web 3D e apps com acabamento de produto, a partir do Rio de Janeiro."
    return documento(W, H, titulo, desc, defs_base(t, e), "\n".join(corpo), css)


def agenda(t, e, tema, mob, ag):
    W = 128 if mob else 320
    H = 222 if mob else 300
    m = e["m"]
    cx, cy, cw, ch = m, m, W - 2 * m, H - 2 * m
    vagas, ocupadas = ag["vagas"], ag["ocupadas"]
    livres = max(vagas - ocupadas, 0)
    mes = ag["mes"]
    css = """
.respira{animation:respira 4.2s ease-in-out infinite}
@keyframes respira{0%,100%{opacity:1}50%{opacity:.38}}
"""
    corpo = [cartao(cx, cy, cw, ch, t, e)]
    if not mob:
        px = cx + 28
        corpo.append(rotulo(px, cy + 46, f"AGENDA DE {mes.upper()}", t, 13.5))
        r_poco, r_luz, passo, ly = 17, 9.5, 46, cy + 92
    else:
        px = cx + 12
        corpo.append(rotulo(px, cy + 27, "AGENDA", t, 10.5))
        r_poco, r_luz, passo, ly = 11, 6, 30, cy + 54
    for i in range(vagas):
        lx = px + r_poco + i * passo
        corpo.append(f'<circle cx="{lx}" cy="{ly}" r="{r_poco}" fill="{t["poco"]}" filter="url(#poco)"/>')
        if i < ocupadas:
            if t["brilho_lampada"]:
                corpo.append(f'<circle cx="{lx}" cy="{ly}" r="{r_luz + 1}" fill="{t["lampada"]}" opacity="{t["brilho_lampada"]}" filter="url(#halo)"/>')
            corpo.append(f'<circle cx="{lx}" cy="{ly}" r="{r_luz}" fill="{t["lampada"]}" filter="url(#saliente)"/>')
        else:
            sw = 2.4 if not mob else 1.8
            corpo.append(f'<g class="respira"><circle cx="{lx}" cy="{ly}" r="{r_luz}" fill="none" stroke="{t["acento"]}" stroke-width="{sw}"/>'
                         f'<circle cx="{lx}" cy="{ly}" r="{r_luz * 0.32:.2f}" fill="{t["acento"]}"/></g>')
    if not mob:
        leg = f"{ocupadas} ocupadas · {livres} livre" + ("s" if livres != 1 else "")
        corpo.append(texto(px, cy + 140, leg, "s", 15.5, t["txt2"]))
        corpo.append(texto(px, cy + 176, "Agenda aberta", "s", 25, t["txt"], 700, -0.5))
        corpo.append(texto(px, cy + 205, f"para {mes}", "s", 25, t["txt"], 700, -0.5))
        bx, by, bw, bh = px, cy + 222, 196, 40
        corpo.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="{bh / 2}" fill="{t["acento"]}" filter="url(#saliente)"/>')
        corpo.append(texto(bx + 20, by + 26, "Pedir orçamento", "s", 16.5, t["acento_txt"], 700))
        corpo.append(texto(bx + bw - 20, by + 26, "→", "s", 17, t["acento_txt"], 700, ancora="end"))
    else:
        leg = f"{livres} vaga livre" if livres == 1 else f"{livres} vagas livres"
        corpo.append(texto(px, cy + 88, leg, "s", 12, t["txt2"]))
        corpo.append(texto(px, cy + 118, "Aberta", "s", 16.5, t["txt"], 700, -0.3))
        corpo.append(texto(px, cy + 138, f"em {mes}", "s", 16.5, t["txt"], 700, -0.3))
        bx, by, bw, bh = px, cy + 158, cw - 24, 32
        corpo.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="{bh / 2}" fill="{t["acento"]}" filter="url(#saliente)"/>')
        corpo.append(texto(bx + bw / 2, by + 21, "Orçar →", "s", 13.5, t["acento_txt"], 700, ancora="middle"))
    titulo = f"Agenda de {mes}: {ocupadas} de {vagas} vagas ocupadas, {livres} livre. Pedir orçamento."
    desc = "Três luzes de vaga: as acesas estão ocupadas, a de contorno lima está livre. O ladrilho abre o formulário de orçamento."
    return documento(W, H, titulo, desc, defs_base(t, e), "\n".join(corpo), css)


def icone(nome, x, y, s, t, mob):
    """Desenho em relevo dentro de um poco quadrado de lado s (canto superior esquerdo em x, y)."""
    c = s / 2
    X, Y = x + c, y + c
    sw = 1.7 if not mob else 1.3
    a = t["acento"]
    if nome == "ia":
        # nucleo com orbita inclinada e um satelite lima
        return (f'<g filter="url(#saliente)"><circle cx="{X}" cy="{Y}" r="{s * .13:.2f}" fill="{t["icone"]}"/></g>'
                f'<ellipse cx="{X}" cy="{Y}" rx="{s * .34:.2f}" ry="{s * .14:.2f}" transform="rotate(-24 {X} {Y})" fill="none" stroke="{t["icone2"]}" stroke-width="{sw}"/>'
                f'<circle cx="{X + s * .29:.2f}" cy="{Y - s * .15:.2f}" r="{s * .055:.2f}" fill="{a}"/>')
    if nome == "web3d":
        # cubo isometrico com tres faces de luz diferente
        r = s * .3
        h = r * 0.5
        top = f"{X},{Y - r} {X + r * .87:.2f},{Y - h} {X},{Y} {X - r * .87:.2f},{Y - h}"
        esq = f"{X - r * .87:.2f},{Y - h} {X},{Y} {X},{Y + r} {X - r * .87:.2f},{Y + h}"
        dir_ = f"{X + r * .87:.2f},{Y - h} {X},{Y} {X},{Y + r} {X + r * .87:.2f},{Y + h}"
        return (f'<g filter="url(#saliente)"><polygon points="{top}" fill="{t["face1"]}"/>'
                f'<polygon points="{esq}" fill="{t["face2"]}"/><polygon points="{dir_}" fill="{t["face3"]}"/></g>'
                f'<circle cx="{X}" cy="{Y - r}" r="{s * .05:.2f}" fill="{a}"/>')
    if nome == "apps":
        # quatro componentes; um deles selecionado em lima
        q = s * .21
        g = s * .07
        x0, y0 = X - q - g / 2, Y - q - g / 2
        partes = []
        for i in range(2):
            for j in range(2):
                cor = a if (i, j) == (1, 1) else t["icone"]
                partes.append(f'<rect x="{x0 + j * (q + g):.2f}" y="{y0 + i * (q + g):.2f}" width="{q:.2f}" height="{q:.2f}" rx="{q * .28:.2f}" fill="{cor}"/>')
        return f'<g filter="url(#saliente)">{"".join(partes)}</g>'
    return ""


SERVICOS = {
    "ia": {
        "titulo": "IA e agentes", "titulo_cel": ["IA e", "agentes"],
        "linhas": ["Agentes com memória e", "limites, no ar 24 horas."],
        "projeto": "ORBIT · APP iOS", "projeto_cel": "Orbit",
        "alt": "IA e agentes: Orbit, app iOS de agentes que trabalham 24 horas na nuvem.",
    },
    "web3d": {
        "titulo": "Web 3D e motion", "titulo_cel": ["Web 3D e", "motion"],
        "linhas": ["Three.js e GSAP contando", "o produto com o scroll."],
        "projeto": "WEB 3D · LOJA 3D", "projeto_cel": "Web 3D",
        "alt": "Web 3D e motion: loja 3D com scroll cinematográfico.",
    },
    "apps": {
        "titulo": "Apps e design systems", "titulo_cel": ["Apps e", "design", "systems"],
        "linhas": ["Tokens, componentes e", "relevo até o último pixel."],
        "projeto": "NIHONGO · METRIC FLOW", "projeto_cel": "Nihongo",
        "alt": "Apps e design systems: Nihongo e Metric Flow.",
    },
}


def servico(nome, t, e, tema, mob):
    d = SERVICOS[nome]
    W = 128 if mob else 320
    H = 178 if mob else 252
    m = e["m"]
    cx, cy, cw, ch = m, m, W - 2 * m, H - 2 * m
    corpo = [cartao(cx, cy, cw, ch, t, e)]
    if not mob:
        px, s = cx + 26, 54
        corpo.append(f'<rect x="{px}" y="{cy + 26}" width="{s}" height="{s}" rx="14" fill="{t["poco"]}" filter="url(#poco)"/>')
        corpo.append(icone(nome, px, cy + 26, s, t, mob))
        corpo.append(texto(px, cy + 120, d["titulo"], "s", 22.5, t["txt"], 700, -0.4))
        corpo.append(texto(px, cy + 150, d["linhas"][0], "s", 17, t["txt2"]))
        corpo.append(texto(px, cy + 172, d["linhas"][1], "s", 17, t["txt2"]))
        corpo.append(rotulo(px, cy + 205, d["projeto"], t, 12.5))
    else:
        px, s = cx + 12, 36
        corpo.append(f'<rect x="{px}" y="{cy + 12}" width="{s}" height="{s}" rx="10" fill="{t["poco"]}" filter="url(#poco)"/>')
        corpo.append(icone(nome, px, cy + 12, s, t, mob))
        for i, s_ in enumerate(d["titulo_cel"]):
            corpo.append(texto(px, cy + 74 + i * 19, s_, "s", 16.5, t["txt"], 700, -0.3))
        corpo.append(texto(px, cy + 150, d["projeto_cel"], "s", 12.5, t["txt2"]))
    return documento(W, H, d["alt"], "Ladrilho de serviço da grade bento.", defs_base(t, e), "\n".join(corpo))


PASSOS = [
    ("Diagnóstico", ["Conversa para achar o", "problema que importa."], "Uma conversa para achar o que importa."),
    ("Escopo fechado", ["Requisitos e preço no", "papel antes do código."], "Requisitos e preço antes do código."),
    ("Entregas semanais", ["Algo rodando para você", "testar toda semana."], "Algo rodando para testar toda semana."),
    ("Entrega limpa", ["Código, acessos e docs", "sem pontas soltas."], "Código, acessos e docs sem pontas soltas."),
]


def processo(t, e, tema, mob):
    W = 384 if mob else 960
    m = e["m"]
    a = t["acento"]
    dur, atraso = 4.2, 0.6
    n = len(PASSOS)
    if not mob:
        H = 250
        cx, cy, cw, ch = m, m, W - 2 * m, H - 2 * m
        px = cx + 36
        col = (cw - 72) / n
        ny = cy + 92
        nos = [px + 22 + i * col for i in range(n)]
        r = 22
        x1, y1, x2, y2 = nos[0], ny, nos[-1], ny
    else:
        H = 292
        cx, cy, cw, ch = m, m, W - 2 * m, H - 2 * m
        px = cx + 18
        passo_y = 58
        nos = [cy + 66 + i * passo_y for i in range(n)]
        r = 15
        nx = px + r
        x1, y1, x2, y2 = nx, nos[0], nx, nos[-1]
    comp = abs(x2 - x1) + abs(y2 - y1)
    css = f"""
.fio{{stroke-dasharray:{comp:.1f};animation:acende {dur}s cubic-bezier(.45,0,.25,1) {atraso}s both}}
@keyframes acende{{from{{stroke-dashoffset:{comp:.1f}}}to{{stroke-dashoffset:0}}}}
.no{{animation:liga .7s ease-out both}}
@keyframes liga{{from{{opacity:0}}to{{opacity:1}}}}
"""
    for i in range(n):
        css += f".n{i}{{animation-delay:{atraso + dur * (i / (n - 1)) * 0.92:.2f}s}}\n"
    corpo = [cartao(cx, cy, cw, ch, t, e)]
    corpo.append(rotulo(px, cy + (46 if not mob else 30), "COMO TRABALHO", t, 13.5 if not mob else 11))
    if not mob:
        corpo.append(rotulo(cx + cw - 36, cy + 46, "DO PRIMEIRO CONTATO À ENTREGA", t, 13.5, "end"))
    sw = 3 if not mob else 2.2
    # sulco gravado + fio que acende uma vez
    off = 1.2 if not mob else .9
    corpo.append(f'<line x1="{fmt(x1)}" y1="{fmt(y1 + off)}" x2="{fmt(x2)}" y2="{fmt(y2 + off)}" stroke="{t["sulco_luz"]}" stroke-width="{sw}" stroke-linecap="round"/>')
    corpo.append(f'<line x1="{fmt(x1)}" y1="{fmt(y1)}" x2="{fmt(x2)}" y2="{fmt(y2)}" stroke="{t["sulco"]}" stroke-width="{sw}" stroke-linecap="round"/>')
    corpo.append(f'<line class="fio" x1="{fmt(x1)}" y1="{fmt(y1)}" x2="{fmt(x2)}" y2="{fmt(y2)}" stroke="{a}" stroke-width="{sw * .62:.2f}" stroke-linecap="round"/>')
    for i, (nome, linhas, curta) in enumerate(PASSOS):
        if not mob:
            nx_, ny_ = nos[i], ny
        else:
            nx_, ny_ = nx, nos[i]
        corpo.append(f'<circle cx="{fmt(nx_)}" cy="{fmt(ny_)}" r="{r}" fill="{t["card"]}" filter="url(#saliente)"/>')
        corpo.append(f'<circle class="no n{i}" cx="{fmt(nx_)}" cy="{fmt(ny_)}" r="{r - (1.5 if not mob else 1.1)}" fill="none" stroke="{a}" stroke-width="{1.6 if not mob else 1.2}"/>')
        corpo.append(texto(nx_, ny_ + (4.6 if not mob else 3.6), f"{i + 1:02d}", "m", 13 if not mob else 10, t["txt"], 600, ancora="middle"))
        if not mob:
            tx = nx_ - r
            corpo.append(texto(tx, ny + 64, nome, "s", 19.5, t["txt"], 700, -0.3))
            corpo.append(texto(tx, ny + 92, linhas[0], "s", 16.5, t["txt2"]))
            corpo.append(texto(tx, ny + 113, linhas[1], "s", 16.5, t["txt2"]))
        else:
            tx = nx + r + 14
            corpo.append(texto(tx, ny_ - 2, nome, "s", 16, t["txt"], 700, -0.2))
            corpo.append(texto(tx, ny_ + 16, curta, "s", 12.5, t["txt2"]))
    titulo = "Como trabalho: diagnóstico, escopo fechado, entregas semanais e entrega limpa."
    desc = "Quatro etapas ligadas por um fio que acende devagar, uma única vez."
    return documento(W, H, titulo, desc, defs_base(t, e), "\n".join(corpo), css)


def calendario_grade(cal):
    """Converte a lista [data, nivel] em celulas (coluna, linha, nivel, data). Semana comeca no domingo."""
    d0 = dt.date.fromisoformat(cal[0][0])
    pad = (d0.weekday() + 1) % 7
    cel = []
    for i, (dia, n) in enumerate(cal):
        k = i + pad
        cel.append((k // 7, k % 7, int(n), dt.date.fromisoformat(dia)))
    ncol = cel[-1][0] + 1
    return cel, ncol


def ano(t, e, tema, mob, dados):
    cal = dados["calendario"][-371:]
    cel, ncol = calendario_grade(cal)
    total, ativos, pico = dados["contribuicoes_ano"], dados["dias_ativos"], dados["maior_dia"]
    W = 384 if mob else 960
    m = e["m"]
    defs_cal = ""
    for nv, (c1, c2) in enumerate(t["cal"]):
        defs_cal += (f'<linearGradient id="nv{nv}" x1="0" y1="0" x2="0" y2="1">'
                     f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')
    k = e["k"] if not mob else 0.6
    defs_cal += f"""
<filter id="ressalto" x="-5%" y="-5%" width="110%" height="115%" color-interpolation-filters="sRGB">
  <feGaussianBlur in="SourceAlpha" stdDeviation="{fmt(1.1*k)}" result="a"/>
  <feOffset in="a" dx="{fmt(1.1*k)}" dy="{fmt(1.6*k)}" result="a2"/>
  <feFlood flood-color="#000" flood-opacity="{t['cal_sombra']}"/>
  <feComposite in2="a2" operator="in" result="sombra"/>
  <feGaussianBlur in="SourceAlpha" stdDeviation="{fmt(1*k)}" result="b"/>
  <feOffset in="b" dx="{fmt(-0.8*k)}" dy="{fmt(-0.9*k)}" result="b2"/>
  <feFlood flood-color="#fff" flood-opacity="{t['cal_luz']}"/>
  <feComposite in2="b2" operator="in" result="luz"/>
  <feMerge><feMergeNode in="luz"/><feMergeNode in="sombra"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="brilhopico" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="{fmt(3*k)}"/></filter>"""

    def bloco(cols, x0, y0, passo, lado, rx, tam_mes):
        """Desenha as colunas pedidas a partir de (x0, y0). Devolve (svg, posicao do pico)."""
        cavadas, salientes, meses, pico_xy = [], [], [], None
        c0 = cols[0]
        ultimo_rot = -9
        for (c, lin, nv, dia) in cel:
            if c not in cols:
                continue
            x = x0 + (c - c0) * passo
            y = y0 + lin * passo
            r = f'<rect x="{x:.1f}" y="{y:.1f}" width="{lado}" height="{lado}" rx="{rx}" fill="url(#nv{nv})"/>'
            (salientes if nv else cavadas).append(r)
            if nv == 4:
                pico_xy = (x + lado / 2, y + lado / 2)
            if dia.day == 1 and c - ultimo_rot >= 3:
                meses.append(texto(x, y0 - (9 if not mob else 6), MESES[dia.month - 1], "m", tam_mes, t["rot"], 500))
                ultimo_rot = c
        brilho = ""
        if pico_xy:
            brilho = f'<circle cx="{pico_xy[0]:.1f}" cy="{pico_xy[1]:.1f}" r="{lado * .75:.1f}" fill="{t["acento"]}" opacity="{0.45 if tema == "escuro" else 0.25}" filter="url(#brilhopico)"/>'
        svg = (f'<g>{"".join(cavadas)}</g>{brilho}<g filter="url(#ressalto)">{"".join(salientes)}</g>'
               + "".join(meses))
        return svg, pico_xy

    corpo_cal = []
    if not mob:
        H = 318
        cx, cy, cw, ch = m, m, W - 2 * m, H - 2 * m
        px = cx + 36
        largura = cw - 72
        passo = largura / ncol
        lado = round(passo - 3.4, 1)
        corpo_cal.append(rotulo(px, cy + 46, "ANO EM RELEVO", t, 13.5))
        # escala no topo direito
        ex = cx + cw - 36
        q, g = 13, 4
        xs = ex - 5 * q - 4 * g - 40
        corpo_cal.append(texto(xs - 10, cy + 46, "menos", "m", 12.5, t["rot"], 500, ancora="end"))
        esc = "".join(f'<rect x="{xs + i * (q + g)}" y="{cy + 35}" width="{q}" height="{q}" rx="3" fill="url(#nv{i})"/>' for i in range(5))
        corpo_cal.append(f'<g>{esc[:esc.find("/>") + 2]}</g><g filter="url(#ressalto)">{esc[esc.find("/>") + 2:]}</g>')
        corpo_cal.append(texto(ex, cy + 46, "mais", "m", 12.5, t["rot"], 500, ancora="end"))
        y0 = cy + 100
        svg, pxy = bloco(range(ncol), px, y0, passo, lado, 3, 12.5)
        corpo_cal.append(svg)
        base = y0 + 7 * passo
        ly = cy + ch - 30
        corpo_cal.append(f'<text x="{px}" y="{ly}" class="s" font-size="19" fill="{t["txt2"]}">'
                         f'<tspan font-weight="700" fill="{t["txt"]}">{br(total)}</tspan> contribuições'
                         f'<tspan dx="10" fill="{t["rot"]}">·</tspan>'
                         f'<tspan dx="10" font-weight="700" fill="{t["txt"]}">{ativos}</tspan> dias ativos</text>')
        if pxy:
            # anotacao discreta do pico, ligada a celula por um fio
            dia_pico = next(d for (_, _, nv, d) in cel if nv == 4)
            corpo_cal.append(f'<line x1="{pxy[0]:.1f}" y1="{base + 2:.1f}" x2="{pxy[0]:.1f}" y2="{ly - 18:.1f}" stroke="{t["rot"]}" stroke-width="1"/>')
            corpo_cal.append(texto(pxy[0] + 6, ly, f"pico: {pico} em {dia_pico.day} de {MESES_LONGOS[dia_pico.month - 1]}", "m", 12.5, t["rot"], 500, ancora="end"))
    else:
        H = 374
        cx, cy, cw, ch = m, m, W - 2 * m, H - 2 * m
        px = cx + 16
        largura = cw - 32
        meio = (ncol + 1) // 2
        passo = largura / meio
        lado = round(passo - 2.4, 1)
        corpo_cal.append(rotulo(px, cy + 30, "ANO EM RELEVO", t, 11))
        y1 = cy + 66
        svg1, p1 = bloco(range(0, meio), px, y1, passo, lado, 2.2, 10)
        y2 = y1 + 7 * passo + 34
        svg2, p2 = bloco(range(meio, ncol), px, y2, passo, lado, 2.2, 10)
        corpo_cal += [svg1, svg2]
        ly = cy + ch - 42
        corpo_cal.append(f'<text x="{px}" y="{ly}" class="s" font-size="16" fill="{t["txt2"]}">'
                         f'<tspan font-weight="700" fill="{t["txt"]}">{br(total)}</tspan> contribuições</text>')
        corpo_cal.append(f'<text x="{px}" y="{ly + 21}" class="s" font-size="14" fill="{t["txt2"]}">'
                         f'<tspan font-weight="700" fill="{t["txt"]}">{ativos}</tspan> dias ativos · pico de {pico}</text>')
        ex = cx + cw - 16
        q, g = 10, 3
        xs = ex - 5 * q - 4 * g
        esc = "".join(f'<rect x="{xs + i * (q + g)}" y="{ly - 10}" width="{q}" height="{q}" rx="2.2" fill="url(#nv{i})"/>' for i in range(5))
        corpo_cal.append(f'<g>{esc[:esc.find("/>") + 2]}</g><g filter="url(#ressalto)">{esc[esc.find("/>") + 2:]}</g>')
        corpo_cal.append(texto(ex, ly + 18, "menos · mais", "m", 10, t["rot"], 500, ancora="end"))
    corpo = [cartao(cx, cy, cw, ch, t, e)] + corpo_cal
    titulo = f"Ano em relevo: {br(total)} contribuições e {ativos} dias ativos no último ano, com pico de {pico} num dia."
    desc = "Calendário real de contribuições do GitHub desenhado em relevo; só o dia mais intenso fica em lima."
    return documento(W, H, titulo, desc, defs_base(t, e) + defs_cal, "\n".join(corpo))


# ---------------------------------------------------------------- saida

def variantes():
    for tema in ("escuro", "claro"):
        for tela in ("desk", "cel"):
            suf = ("-cel" if tela == "cel" else "") + ("-claro" if tema == "claro" else "")
            yield tema, tela, suf


NIVEIS_GQL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def de_graphql(bruto):
    """Aceita a resposta crua da API GraphQL (contributionCalendar) e devolve o formato de dados.json."""
    cal = bruto["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    dias = [d for w in cal["weeks"] for d in w["contributionDays"]]
    return {
        "calendario": [[d["date"], NIVEIS_GQL.get(d["contributionLevel"], 0)] for d in dias],
        "contribuicoes_ano": cal["totalContributions"],
        "dias_ativos": sum(1 for d in dias if d["contributionCount"] > 0),
        "maior_dia": max(d["contributionCount"] for d in dias),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dados", default=str(DADOS_PADRAO))
    ap.add_argument("--agenda", default=str(AGENDA_PADRAO))
    ap.add_argument("--so", choices=["hero", "agenda", "servicos", "processo", "ano"])
    a = ap.parse_args()
    dados = json.loads(Path(a.dados).read_text())
    if "data" in dados:  # resposta crua do GraphQL, vinda da Action diaria
        dados = de_graphql(dados)
    ag = json.loads(Path(a.agenda).read_text())
    ASSETS.mkdir(exist_ok=True)
    feitos = 0
    for tema, tela, suf in variantes():
        t, e, mob = TEMAS[tema], ESCALAS[tela], tela == "cel"
        pecas = {
            "hero": lambda: {"hero": hero(t, e, tema, mob)},
            "agenda": lambda: {"agenda": agenda(t, e, tema, mob, ag)},
            "servicos": lambda: {n: servico(n, t, e, tema, mob) for n in SERVICOS},
            "processo": lambda: {"processo": processo(t, e, tema, mob)},
            "ano": lambda: {"ano": ano(t, e, tema, mob, dados)},
        }
        for chave, fn in pecas.items():
            if a.so and a.so != chave:
                continue
            for nome, svg in fn().items():
                (ASSETS / f"{nome}{suf}.svg").write_text(svg)
                feitos += 1
    print(f"{feitos} SVGs gravados em {ASSETS}")


if __name__ == "__main__":
    main()
