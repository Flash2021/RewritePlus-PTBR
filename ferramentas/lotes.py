# Lotes de tradução a partir de traducao/alinhamento.json (gerado por alinha.py).
# Cada linha: id|quem|JP|EN     (JP "^" = o japonês desta fala está na linha de cima; "" = sem japonês)
# Tradução: traducao/pt/NNN.txt com linhas  id|texto   (uma por fala do lote)
import json, re, os
from alinha import en, jp, NAMAE, eh_texto_en
AL = json.load(open('../traducao/alinhamento.json'))
DEBUG = re.compile(r'^\s*(NO|ID):\s*$|KFX resync|^[A-Za-z]+ ED$|^Sizuru ED$')
def falante(lista, i):
    if i > 0 and lista[i-1] in NAMAE: return NAMAE[lista[i-1]] or lista[i-1]
    return ''
def ordem(k):  # história primeiro, depois sistema
    return (0 if k.startswith('seen') else 1, k)
def itens():
    out = []
    for k in sorted(AL, key=ordem):
        e = en[k]; j = jp.get(k, [])
        for x in sorted(AL[k], key=int):
            i = int(x); t = e[i]
            if DEBUG.search(t): continue
            v = AL[k][x]
            if v == ['^']: base = '^'
            elif k == 'seen09200': base = t
            else: base = ' / '.join(j[a] for a in v)
            out.append((k + ':' + x, falante(e, i), base, t))
    return out
if __name__ == '__main__':
    its = itens()
    os.makedirs('../traducao/lotes', exist_ok=True); os.makedirs('../traducao/pt', exist_ok=True)
    TAM = 300; n = 0
    for p in range(0, len(its), TAM):
        with open('../traducao/lotes/%03d.txt' % n, 'w', encoding='utf-8') as f:
            for it in its[p:p+TAM]: f.write('|'.join(it) + '\n')
        n += 1
    json.dump([it[0] for it in its], open('../traducao/ids.json', 'w'))
    print(len(its), 'falas,', n, 'lotes')
