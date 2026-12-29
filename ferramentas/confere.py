# Mostra quanto falta e acusa erros nos arquivos traducao/pt/*.txt
import json, os, re, sys, glob
ids = json.load(open('../traducao/ids.json')); conj = set(ids)
pt = {}; erros = []
for f in sorted(glob.glob('../traducao/pt/*.txt')):
    for n, l in enumerate(open(f, encoding='utf-8').read().split('\n'), 1):
        if not l.strip(): continue
        if '|' not in l: erros.append('%s:%d sem |' % (f, n)); continue
        i, t = l.split('|', 1)
        if i not in conj: erros.append('%s:%d id desconhecido %s' % (f, n, i)); continue
        if t == '': erros.append('%s:%d vazio %s' % (f, n, i))
        pt[i] = t
lotes = sorted(glob.glob('../traducao/lotes/*.txt'))
prontos = 0
for lf in lotes:
    li = [l.split('|')[0] for l in open(lf, encoding='utf-8').read().split('\n') if l]
    if all(i in pt for i in li): prontos += 1
print('traduzidas %d de %d (%.1f%%), lotes completos %d de %d' % (len(pt), len(ids), 100*len(pt)/len(ids), prontos, len(lotes)))
for e in erros[:50]: print('ERRO', e)
