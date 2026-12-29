# -*- coding: utf-8 -*-
"""Recria os arquivos grandes de videos/analise que não vão no repositório (são tirados dos vídeos do jogo):
  op00_steam.ogv, ys00_en_steam.ogv, ys00_steam.ogv  = o Ogg Theora de dentro dos .omv originais
  ys00_vermelho.npy                                  = descompactado de ys00_vermelho.zip
Rode antes ferramentas/copia_originais.py.  uso: python videos/prepara_analise.py
"""
import os, sys, zipfile
VID = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(VID); A = os.path.join(VID, 'analise')
sys.path.insert(0, VID)
import omv
B = os.path.join(RAIZ, 'backup')
for ogv, src in (('op00_steam.ogv', 'omv_original/op00.omv'), ('ys00_en_steam.ogv', 'omv_original/ys00_en.omv'), ('ys00_steam.ogv', 'omv_extra/ys00.omv')):
    s = os.path.join(B, src)
    if not os.path.exists(s): print('falta', s); continue
    open(os.path.join(A, ogv), 'wb').write(omv.le_omv(open(s, 'rb').read())[3]); print(ogv, 'ok')
with zipfile.ZipFile(os.path.join(A, 'ys00_vermelho.zip')) as z: z.extractall(A)
print('ys00_vermelho.npy ok')
