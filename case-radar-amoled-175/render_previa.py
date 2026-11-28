#!/usr/bin/env python3
"""Imagens de conferencia das pecas geradas por gerar_stl.py (rode gerar_stl.py antes).
Uso: xvfb-run -a python3 render_previa.py"""
import math
import os

from PIL import Image, ImageDraw

import gerar_mockups as m
import gerar_stl as g

AQUI = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(AQUI, "_ref")
CORPO, TAMPA = (0.17, 0.18, 0.20), (0.36, 0.38, 0.42)
COR = {"vidro": (0.02, 0.02, 0.03), "pilha": (0.30, 0.31, 0.33), "pcb": (0.10, 0.28, 0.62),
       "metal": (0.80, 0.68, 0.30), "altos": (0.75, 0.75, 0.72), "plug": (0.92, 0.92, 0.90)}
MOD = ("vidro", "pilha", "pcb", "metal", "altos")


def folha(op, titulo, sub, notas, tem_tampa=False):
    n, incl, pos = op["nome"], op["incl"], op["pos"]
    a = math.radians(incl)
    nrm = (0.0, -math.cos(a), math.sin(a))                # para fora da tela
    vv = (0.0, math.sin(a), math.cos(a))                  # para cima, ao longo da tela
    tex = os.path.join(m.TMP, "radar.png")
    m.textura_radar(tex)
    L, H, P = op["dims"]
    foco = (0, P * 0.35, H * 0.48)

    def desloca(ator, vetor, d):
        ator.SetPosition(vetor[0] * d, vetor[1] * d, vetor[2] * d)
        return ator

    def cena(opac=1.0, fora=0.0, desce=0.0, tras=0.0, modulo=True, plug=True, tampa=tem_tampa, mesa=True):
        at = [m.ator_stl(os.path.join(REF, f"{n}_corpo.stl"), CORPO if opac == 1.0 else (0.6, 0.62, 0.66), opac)]
        if modulo:
            at += [desloca(m.ator_stl(os.path.join(REF, f"{n}_{k}.stl"), COR[k]), nrm, fora) for k in MOD]
            at.append(desloca(m.ator_tela(tex, incl, pos), nrm, fora))
        if plug:
            at.append(desloca(m.ator_stl(os.path.join(REF, f"{n}_plug.stl"), COR["plug"]), vv, -desce))
        if tampa:
            at.append(desloca(m.ator_stl(os.path.join(REF, f"{n}_tampa.stl"), TAMPA), nrm, -tras))
        if mesa:
            at.append(m.ator_mesa())
        return at

    impressao = [m.ator_stl(os.path.join(AQUI, "stl", f"opcao_{n}.stl"), CORPO), m.ator_mesa()]
    if tem_tampa:
        t = m.ator_stl(os.path.join(AQUI, "stl", f"opcao_{n}_tampa.stl"), TAMPA)
        t.SetPosition(72, 20, 0)
        impressao.append(t)
    vistas = [
        ("Frente", cena(), (-150, -300, 165), foco, dict(zoom=1.0)),
        ("Trás" + (" — com a tampa" if tem_tampa else " — aberto, com o plugue em L no canal"), cena(),
         (150, 330, 170), foco, dict(zoom=1.0)),
        ("Montagem: tela pela frente" + (", tampa por trás" if tem_tampa else ", plugue por baixo"),
         cena(fora=26, desce=g.CURSO_USB, tras=24, mesa=False), (-400, 60, 200), foco, dict(zoom=0.72)),
        ("Peça vazia, por trás: vigas de apoio e nervuras", cena(modulo=False, plug=False, tampa=False, mesa=False),
         (90, 330, 200), foco, dict(zoom=0.95)),
        ("Lateral em corte", cena(opac=0.22, mesa=False), (-600, foco[1], foco[2]),
         foco, dict(paralelo=True, escala=64)),
        ("Posição de impressão", impressao, (170, -260, 190), (30 if tem_tampa else 0, 10, 20), dict(zoom=0.8)),
    ]
    W, Hh, topo, rod = 1800, 2100, 120, 60 + 40 * len(notas)
    sh = Image.new("RGB", (W, topo + Hh + rod), "white")
    d = ImageDraw.Draw(sh)
    d.text((40, 28), titulo, fill=(20, 22, 28), font=m.fonte(48, True))
    d.text((40, 86), f"{sub}  ·  {L:.0f} × {H:.0f} × {P:.0f} mm (largura × altura × profundidade)  ·  "
                     f"tela inclinada {incl:.0f}° para trás", fill=(70, 74, 84), font=m.fonte(26))
    for i, (rot, at, cam, fc, kw) in enumerate(vistas):
        arq = os.path.join(m.TMP, f"{n}_{i}.png")
        m.render(arq, at, cam, fc, **kw)
        x, y = (i % 2) * 900, topo + (i // 2) * 700
        sh.paste(Image.open(arq), (x, y))
        d.text((x + 24, y + 18), rot, fill=(30, 32, 40), font=m.fonte(26, True))
    y = topo + Hh + 24
    for linha in notas:
        d.text((40, y), "•  " + linha, fill=(40, 44, 52), font=m.fonte(26))
        y += 40
    arq = os.path.join(AQUI, f"previa_opcao_{n}.png")
    sh.save(arq)
    print(arq)


def main():
    comum = ["A tela entra pela frente: apoia nos 3 espaçadores e 3 nervuras apertam de leve a borda da placa.",
             "O plugue em L entra por baixo num canal aberto atrás; sai sem desmontar nada."]
    folha(g.opcao_a(), "Opção A — Console de radar", "Peça única", comum + [
        "Face inclinada, duas laterais e piso; aberto atrás. O cabo sai rente à mesa pelo rasgo do piso."])
    folha(g.opcao_b(), "Opção B — Instrumento sobre pedestal", "Suporte + tampa traseira", comum + [
        "A tampa cobre o verso do módulo; 3 parafusos M2×6 passam por ela e pelas vigas e prendem o display.",
        "Cabeça, pescoço e pé em garfo; o cabo sai entre os dois braços do pé."], tem_tampa=True)


if __name__ == "__main__":
    main()
