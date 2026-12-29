# Copia do EN as falas que sao so espaco (o Write as apaga) - roda em todos os pt/*.txt
import glob
en = {}
for lf in glob.glob('../traducao/lotes/*.txt'):
    for l in open(lf, encoding='utf-8').read().split('\n'):
        if not l: continue
        p = l.split('|')
        en[p[0]] = p[-1]
for f in sorted(glob.glob('../traducao/pt/*.txt')):
    ls = open(f, encoding='utf-8').read().split('\n'); mud = 0
    for n, l in enumerate(ls):
        if '|' not in l: continue
        i, t = l.split('|', 1)
        e = en.get(i)
        if e is not None and e.strip() == '' and t != e:
            ls[n] = i + '|' + e; mud += 1
    if mud:
        open(f, 'w', encoding='utf-8', newline='\n').write('\n'.join(ls)); print(f, mud)
