# -*- coding: utf-8 -*-
"""Gera instalador/videos/*.omvp (remendos dos 13 vídeos) a partir de backup/omv_original e dos vídeos
traduzidos (pasta mov de um jogo com a tradução, ou videos/saida).
uso: python instalador/ferramentas/faz_remendos.py "<pasta com os .omv traduzidos>"
"""
import os, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = os.path.dirname(R)
T = sys.argv[1]; O = os.path.join(P, 'backup', 'omv_original'); V = os.path.join(R, 'videos'); os.makedirs(V, exist_ok=True)
for n in sorted(os.listdir(O)):
    if not n.endswith('.omv'): continue
    t = os.path.join(T, n)
    if not os.path.exists(t): print('falta', t); sys.exit(1)
    subprocess.check_call([sys.executable, os.path.join(R, 'ferramentas', 'faz_remendo.py'), os.path.join(O, n), t, os.path.join(V, n[:-4] + '.omvp')])
