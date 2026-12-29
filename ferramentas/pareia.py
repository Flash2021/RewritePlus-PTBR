# Pareia o japonês (Rewrite+ PC 2017) com o inglês (Steam) cena por cena, string por string.
import json, re, difflib, sys
en = json.load(open('../analise/textos_en.json', encoding='utf-8'))
jp = json.load(open('../analise/textos_jp.json', encoding='utf-8'))
EHJP = re.compile('[\u3040-\u30ff\u4e00-\u9fff\uff01-\uff5e「」…―]')
def eh_fala(x):  # texto de tela (não comando/nome de arquivo/nome interno)
    return bool(x) and '＿' not in x and not re.fullmatch(r'[\w\-\.]+', x)
def tok(x):
    return ('T',) if eh_fala(x) else ('C', x.lower())
def pareia(k):
    a, b = jp.get(k, []), en.get(k, [])
    sm = difflib.SequenceMatcher(None, [tok(x) for x in a], [tok(x) for x in b], autojunk=False)
    pares, sobra_jp, sobra_en = [], [], []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal' or (op == 'replace' and i2-i1 == j2-j1):
            pares += [(i, j) for i, j in zip(range(i1, i2), range(j1, j2))]
        else:
            sobra_jp += [i for i in range(i1, i2) if eh_fala(a[i])]
            sobra_en += [j for j in range(j1, j2) if eh_fala(b[j])]
            pares += [(i, j) for i, j in zip(range(i1, i2), range(j1, j2))]  # provisório, conferir
    return pares, sobra_jp, sobra_en
if __name__ == '__main__':
    tsj = tse = 0
    for k in sorted(set(en) | set(jp)):
        p, sj, se = pareia(k)
        if sj or se:
            tsj += len(sj); tse += len(se)
            print(k, 'JP sem par:', len(sj), 'EN sem par:', len(se))
    print('TOTAL JP sem par', tsj, 'EN sem par', tse)
