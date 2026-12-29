# Alinhamento JP x EN por cena: pontos fixos = comandos/nomes iguais (difflib); entre eles, DP pelo tamanho das frases.
import json, re, difflib, math
en = json.load(open('../analise/textos_en.json', encoding='utf-8'))
jp = json.load(open('../analise/textos_jp.json', encoding='utf-8'))
GX = open('../analise/gameexe.ini', encoding='utf-8').read()
NAMAE = dict(re.findall(r'#NAMAE\s*=\s*"([^"]*)",\s*"([^"]*)"', GX))
TEMJP = re.compile('[\u3040-\u30ff\u4e00-\u9fff]')

def eh_texto_en(x, cena=''):
    """String do pacote EN que aparece na tela e deve ser traduzida."""
    if not x or x in NAMAE or '＿' in x: return False
    if TEMJP.search(x):
        return cena == 'seen09200' and '「' in x
    if re.fullmatch(r'[A-Za-z0-9_$\-\./]+', x):
        # palavras soltas tipo "Road", "Classroom", "Still...", "Tch."
        return bool(re.fullmatch(r'[A-Z][a-z]+\.*|[A-Za-z]+[\.!?]+', x)) and '_' not in x
    return True

def eh_texto_jp(x):
    return bool(x) and x not in NAMAE and '＿' not in x and bool(TEMJP.search(x) or re.search(r'[「」…！？]', x))

def tok_en(x, c): return ('T',) if eh_texto_en(x, c) else ('C', x.lower())
def tok_jp(x): return ('T',) if eh_texto_jp(x) else ('C', x.lower())

def custo(lj, le, r=2.6):
    lj = max(lj, 1); le = max(le, 1)
    return math.log(le / (r * lj)) ** 2

PASSOS = [(1, 1, 0), (2, 1, .6), (1, 2, .6), (3, 1, 1.4), (1, 3, 1.4), (4, 1, 2.2), (1, 0, 2.5), (0, 1, 2.5)]

def dp(J, E):
    """J, E = listas de comprimentos. Devolve lista de (lista_j, lista_e)."""
    n, m = len(J), len(E); INF = 1e18
    best = [[INF]*(m+1) for _ in range(n+1)]; volta = [[None]*(m+1) for _ in range(n+1)]
    best[0][0] = 0
    for i in range(n+1):
        for j in range(m+1):
            b = best[i][j]
            if b >= INF: continue
            for a, c, pen in PASSOS:
                ii, jj = i+a, j+c
                if ii > n or jj > m: continue
                if a and c: cc = custo(sum(J[i:ii]), sum(E[j:jj])) + pen
                else: cc = pen + 0.002 * (sum(J[i:ii]) * 2.6 + sum(E[j:jj]))
                if b + cc < best[ii][jj]:
                    best[ii][jj] = b + cc; volta[ii][jj] = (i, j)
    res = []; i, j = n, m
    while (i, j) != (0, 0):
        pi, pj = volta[i][j]; res.append((list(range(pi, i)), list(range(pj, j)))); i, j = pi, pj
    return res[::-1]

def limpa_len_jp(x): return len(re.sub(r'[「」]', '', x))
def limpa_len_en(x): return len(re.sub(r'["]', '', x))

def alinha(k):
    """Devolve dict índice_EN -> lista de índices JP (texto)."""
    e = en.get(k, []); j = jp.get(k, [])
    te = [tok_en(x, k) for x in e]; tj = [tok_jp(x) for x in j]
    sm = difflib.SequenceMatcher(None, tj, te, autojunk=False)
    res = {}
    def bloco(i1, i2, j1, j2):
        ji = [i for i in range(i1, i2) if tj[i] == ('T',)]
        ei = [x for x in range(j1, j2) if te[x] == ('T',)]
        if not ei: return
        if not ji:
            for x in ei: res[x] = []
            return
        if len(ji) * len(ei) > 4_000_000:  # bloco enorme: corta ao meio pela proporção
            raise RuntimeError('bloco grande %s %d %d' % (k, len(ji), len(ei)))
        for gj, ge in dp([limpa_len_jp(j[i]) for i in ji], [limpa_len_en(e[x]) for x in ei]):
            if ge:
                res[ei[ge[0]]] = [ji[g] for g in gj]
                for x in ge[1:]: res[ei[x]] = ['^']      # continua a fala anterior (o JP está na de cima)
            elif gj:
                # JP sem EN: junta na fala EN anterior já alinhada
                ant = [x for x in res if x < (ei[0] if not res else 10**9)]
                alvo = max((x for x in res if res[x] != ['^']), default=None)
                if alvo is not None: res[alvo] = res[alvo] + [ji[g] for g in gj]
    # pontos fixos: blocos 'equal' com comandos; texto entre eles vai para a DP
    ops = sm.get_opcodes()
    # junta tudo que está entre dois 'equal' de comandos em um bloco só
    i_ant = j_ant = 0
    for op, i1, i2, j1, j2 in ops:
        if op == 'equal':
            # dentro do equal, o texto alterna com comando: cada corrida de T vira um bloco
            ii, jj = i1, j1
            while ii < i2:
                if tj[ii] == ('T',):
                    a = ii
                    while ii < i2 and tj[ii] == ('T',): ii += 1
                    bloco(i_ant, ii, j_ant, j1 + (ii - i1)); 
                    i_ant, j_ant = ii, j1 + (ii - i1)
                else:
                    bloco(i_ant, ii, j_ant, j1 + (ii - i1))
                    ii += 1; i_ant, j_ant = ii, j1 + (ii - i1)
        # replace/insert/delete: acumula até o próximo ponto fixo
    bloco(i_ant, len(j), j_ant, len(e))
    return res
