# -*- coding: utf-8 -*-
"""Reconstrói o cache videos/saida/ys00_pedacos/*.pkl (pacotes Theora já gravados de cada pedaço de 64 quadros)
a partir do vídeo traduzido videos/saida/ys00_en.omv, que sai idêntico ao da v1.0 pelo ferramentas/monta_videos.py.

Com o cache, o ys00_pt.py só regrava os pedaços que você apagar: para mudar uma frase, apague os .pkl dos
quadros onde ela aparece e rode o ys00_pt.py. Os outros pedaços continuam byte a byte iguais aos da v1.0, e
não é preciso refazer a limpeza por LaMa do vídeo inteiro (cerca de 8 horas).
uso: python videos/ys00/refaz_pedacos.py
"""
import os, pickle, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(AQUI)
sys.path.insert(0, VID)
import omv
INI, TAM = 300, 64          # os mesmos do ys00_pt.py (INI e o tam padrão de grava())
ORIG = os.path.join(VID, '..', 'backup', 'omv_original', 'ys00_en.omv')
TRAD = os.path.join(VID, 'saida', 'ys00_en.omv')
PED = os.path.join(VID, 'saida', 'ys00_pedacos')

def pacotes(p):
    h, pages, frames, og = omv.le_omv(open(p, 'rb').read())
    return omv.pacotes_ogg(og)[3:]
o = pacotes(ORIG); t = pacotes(TRAD); N = len(o); assert len(t) == N
kfs = [n for n in range(N) if len(o[n]) and not (o[n][0] & 0x40)]
a = max(k for k in kfs if k <= INI)
os.makedirs(PED, exist_ok=True); n = 0
while a < N:
    b = min(N - 1, a + TAM - 1)
    pickle.dump(t[a:b + 1], open(os.path.join(PED, '%06d_%06d.pkl' % (a, b)), 'wb')); n += 1; a = b + 1
print(n, 'pedaços em', PED)
