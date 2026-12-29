# -*- coding: utf-8 -*-
"""Junta numa pasta (saida/jogo_pt) todos os arquivos traduzidos, do jeito que ficam no jogo, para o
instalador/ferramentas/monta_instalador.py ler. Não mexe no jogo.

Antes: ferramentas/insere.py (saida/SceneEN.pck), ferramentas/grava_gameexe.py (traducao/saida/GameexeEN.dat),
imagens/scripts/grava_todas.py (traducao/saida/g00) e ferramentas/monta_videos.py (videos/saida/*.omv).
uso: python ferramentas/monta_pasta_traduzida.py
"""
import os, shutil, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = os.path.join(RAIZ, 'saida', 'jogo_pt')
if os.path.isdir(J): shutil.rmtree(J)
for d in ('g00', 'mov'): os.makedirs(os.path.join(J, d))
fontes = [(os.path.join(RAIZ, 'saida', 'SceneEN.pck'), 'SceneEN.pck'),
          (os.path.join(RAIZ, 'traducao', 'saida', 'GameexeEN.dat'), 'GameexeEN.dat')]
G = os.path.join(RAIZ, 'traducao', 'saida', 'g00'); M = os.path.join(RAIZ, 'videos', 'saida')
fontes += [(os.path.join(G, f), 'g00/' + f) for f in sorted(os.listdir(G))]
fontes += [(os.path.join(M, f), 'mov/' + f) for f in sorted(os.listdir(M)) if f.endswith('.omv')]
falta = [s for s, _ in fontes if not os.path.exists(s)]
if falta: sys.exit('falta: ' + ', '.join(falta))
for s, d in fontes: shutil.copyfile(s, os.path.join(J, d))
print('%d arquivos em %s' % (len(fontes), J))
