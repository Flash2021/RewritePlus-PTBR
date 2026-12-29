# Teste do gravador: regrava TODAS as cenas (mesmos textos e, depois, textos com acento) e confere tudo.
import sys, time, struct
from grava import *

def secoes(s):
    h = cab(s); ords = sorted(set(o for o, c in h.values()) | {len(s)})
    out = {}
    for k, (o, c) in h.items():
        if k in ('str_index', 'str_list'): continue
        nxt = min(x for x in ords if x > o) if o < len(s) else o
        out[k] = (c, s[o:nxt])
    return out

d, P, nomes, cenas = le_pck()
modo = sys.argv[1] if len(sys.argv) > 1 else 'igual'
trocas = {}
for n, s in zip(nomes, cenas):
    t = textos(s)
    if modo == 'acento':
        t = [x.replace('e', 'é').replace('a', 'ã').replace('c', 'ç') + ' ÁÉÍÓÚâêôõüÇ' if ' ' in x else x for x in t]
    trocas[n] = t
t0 = time.time()
saida = BASE + '/teste/SceneEN_%s.pck' % modo
tam = grava_pck(saida, trocas)
print('gravado', tam, 'bytes em', round(time.time()-t0, 1), 's')
d2, P2, nomes2, cenas2 = le_pck(saida)
assert nomes2 == nomes and P2[:8] == P[:8]
erros = 0
for n, a, b in zip(nomes, cenas, cenas2):
    if textos(b) != trocas[n]: print('TEXTO DIFERENTE', n); erros += 1
    if secoes(a) != secoes(b): print('SEÇÃO DIFERENTE', n); erros += 1
    if modo == 'igual' and textos(a) != textos(b): erros += 1
# fim do arquivo (código-fonte cifrado) igual

cauda = len(d) - 17796780
print('cauda igual', d[-cauda:] == d2[-cauda:])
print('cenas', len(nomes), 'erros', erros)
