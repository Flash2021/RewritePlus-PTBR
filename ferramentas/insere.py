# Grava a tradução (traducao/pt) num SceneEN.pck novo e relê para conferir.
# uso: python insere.py [saida.pck]   (padrão: saida/SceneEN.pck)
import json, glob, os, sys
from siglus import le_pck, textos
from grava import grava_pck
saida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'saida', 'SceneEN.pck')
os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
pt = {}
for f in sorted(glob.glob('../traducao/pt/*.txt')):
    for l in open(f, encoding='utf-8').read().split('\n'):
        if '|' in l:
            i, t = l.split('|', 1)
            if t.strip(): pt[i] = t
d, P, nomes, cenas = le_pck()
trocas = {}
for n, s in zip(nomes, cenas):
    t = textos(s); mud = False
    for i in range(len(t)):
        k = '%s:%d' % (n, i)
        if k in pt: t[i] = pt[k]; mud = True
    if mud: trocas[n] = t
grava_pck(saida, trocas)
d2, P2, n2, c2 = le_pck(saida)
ok = all(textos(c2[n2.index(n)]) == t for n, t in trocas.items())
print('cenas alteradas', len(trocas), 'falas', len(pt), 'relido igual' if ok else 'ERRO NA RELEITURA')
