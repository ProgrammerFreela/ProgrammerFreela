#!/usr/bin/env python3
"""Gera todos os SVGs da p11 "Terminal Bento" em ../assets/.

Cada peca sai em 4 variantes: <peca>.svg (desktop escuro), -claro (desktop claro),
-cel (celular escuro) e -cel-claro (celular claro). Troca para celular em 1012 px.

Uso (precisa de Pillow por causa do retrato ASCII):
  python gerar.py                 tudo
  python gerar.py --so ano        so o calendario (Action diaria)
  python gerar.py --so agenda     so as luzes de vaga
  python gerar.py --dados x.json  outro arquivo de dados (aceita a resposta crua do GraphQL)
"""
import argparse
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import bento as B  # noqa: E402

PECAS_BENTO = ("hero", "agenda", "servicos", "processo", "ano")
PECAS_TERMINAL = ("wordmark", "whoami", "profile-scan", "projetos", "prompt")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dados", default=str(B.DADOS_PADRAO))
    ap.add_argument("--agenda", default=str(B.AGENDA_PADRAO))
    ap.add_argument("--so", choices=PECAS_BENTO + PECAS_TERMINAL)
    a = ap.parse_args()
    dados = json.loads(Path(a.dados).read_text())
    base = json.loads(B.DADOS_PADRAO.read_text()) if B.DADOS_PADRAO.exists() else {}
    if "data" in dados:
        dados = {**base, **B.de_graphql(dados)}
    ag = json.loads(Path(a.agenda).read_text())
    B.ASSETS.mkdir(exist_ok=True)
    precisa_terminal = a.so is None or a.so in PECAS_TERMINAL
    if precisa_terminal:
        import terminal as T
    feitos = 0
    for tema, tela, suf in B.variantes():
        t, e, mob = B.TEMAS[tema], B.ESCALAS[tela], tela == "cel"
        saida = {}
        if a.so in (None, "hero"):
            saida["hero"] = B.hero(t, e, tema, mob)
        if a.so in (None, "agenda"):
            saida["agenda"] = B.agenda(t, e, tema, mob, ag)
        if a.so in (None, "servicos"):
            for n in B.SERVICOS:
                saida[n] = B.servico(n, t, e, tema, mob)
        if a.so in (None, "processo"):
            saida["processo"] = B.processo(t, e, tema, mob)
        if a.so in (None, "ano"):
            saida["ano"] = B.ano(t, e, tema, mob, dados)
        if precisa_terminal:
            for nome, svg in T.janelas(tema, tela, dados).items():
                if a.so in (None, nome):
                    saida[nome] = svg
        for nome, svg in saida.items():
            assert chr(0x2014) not in svg and chr(0x2015) not in svg, nome
            (B.ASSETS / f"{nome}{suf}.svg").write_text(svg)
            feitos += 1
    print(f"{feitos} SVGs gravados em {B.ASSETS}")


if __name__ == "__main__":
    main()
