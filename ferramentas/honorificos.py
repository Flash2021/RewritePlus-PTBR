# Repõe os honoríficos do japonês (regra do usuário 26/12: manter -san/-kun/-chan/-sama/-dono, e senpai/sensei).
# uso: python honorificos.py [--aplica]   (sem --aplica só gera o relatório)
import glob, re, sys, collections, os
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'traducao')
HON = {'さん': 'san', 'くん': 'kun', '君': 'kun', 'ちゃん': 'chan', '様': 'sama', 'さま': 'sama', '殿': 'dono', '先輩': 'senpai', '先生': 'sensei'}
# JP -> formas usadas no PT (a 1a é a que fica quando há troca de forma)
N = {
 '天王寺瑚太朗': ['Tennouji Kotarou'], '瑚太朗': ['Kotarou'], '天王寺': ['Tennouji'], '江坂': ['Esaka'], '千里朱音': ['Senri Akane'], '朱音': ['Akane'],
 '千里': ['Senri'], '西九条': ['Nishikujou'], 'ちはや': ['Chihaya'], '鳳': ['Ohtori'], '静流': ['Sizuru'], 'しず': ['Sizu'], '中津': ['Nakatsu'],
 '此花ルチア': ['Konohana Lucia'], 'ルチア': ['Lucia'], '此花': ['Konohana'], '神戸小鳥': ['Kanbe Kotori'], '小鳥': ['Kotori'], '神戸': ['Kanbe'],
 '吉野': ['Yoshino'], '津久野': ['Tsukuno'], 'ゲンナジー': ['Gennady'], 'ゲン': ['Gen'], '原木': ['Baraki'], '与太郎': ['Tolotarou'], '今宮': ['Imamiya'],
 '篝': ['Kagari', 'Kagarizinha'], 'かがり': ['Kagari', 'Kagarizinha'], '圭介': ['Keisuke'], '井子': ['Iko'], '理香子': ['Rikako'], '井上': ['Inoue'],
 '洲崎': ['Suzaki'], '咲夜': ['Sakuya'], '桜': ['Sakura'], '鈴木': ['Suzuki'], '加藤': ['Katou'], '安倍': ['Abe'], '鶴橋': ['Tsuruhashi'], '田村': ['Tamura'],
 '花子': ['Hanako'], '高砂': ['Takasago'], 'コタ': ['Kota'], '安西': ['Anzai'], '田崎': ['Tasaki'], 'ミナタ': ['Minata'], '岸田隆吾': ['Kishida Ryuugo'],
 '岸田': ['Kishida'], '清水': ['Shimizu'], '本庄': ['Honjou'], '新庄': ['Shinjou'], 'クサ朗': ['Fedorou'], 'アホ朗': ['Bobarou'], 'ヘッポコ太郎': ['Patetikotarou'],
 'ヘタ朗': ['Fracotarou'], '友梨': ['Yuri'], '江戸川': ['Edokawa', 'Edogawa'], '荻野': ['Ogino'], '宮島': ['Miyajima'], '村田': ['Murata'], 'ハナワ': ['Hanawa'],
 '緑橋': ['Midoribashi'], '鷲塚': ['Washizuka'], '守口': ['Moriguchi'], '関目': ['Sekime'], '相川': ['Aikawa'], '春花': ['Haruka'],
 'カシマレイコ': ['Kashima Reiko'], 'ポカパマズ': ['Pokapamaz'], 'カミナリ': ['Kaminari'], '朱': ['Aka', 'Akaninha'], 'ホメ': ['Homé'],
}
# palavra portuguesa que fazia o papel do honorífico e sai junto
TIRA = {'san': r'(?:[Ss]enhorita|[Ss]enhora|[Ss]enhor|[Ss]eu|[Dd]ona) ', 'sama': r'(?:[Ss]enhorita|[Ss]enhora|[Ss]enhor|[Ss]eu|[Dd]ona) ',
        'dono': r'(?:[Ss]enhorita|[Ss]enhora|[Ss]enhor|[Ss]eu|[Dd]ona) ', 'sensei': r'(?:[Pp]rofessora|[Pp]rofessor|[Dd]outora|[Dd]outor) ',
        'senpai': r'(?:[Vv]eterana|[Vv]eterano) ', 'kun': None, 'chan': None}
nomes = sorted(N, key=len, reverse=True)
padrao = re.compile('(' + '|'.join(map(re.escape, nomes)) + ')(' + '|'.join(sorted(HON, key=len, reverse=True)) + ')?')

def ocorrencias_jp(jp):
    """lista (nome, hon ou None) em ordem; nomes mais longos primeiro (o regex alterna por tamanho)"""
    out = []
    for m in padrao.finditer(jp):
        out.append((m.group(1), HON.get(m.group(2)) if m.group(2) else None))
    return out

def aplica(pt, occ):
    por = collections.defaultdict(list)
    for n, h in occ: por[n].append(h)
    flag = []
    for n, hs in por.items():
        if all(h is None for h in hs): continue
        formas = N[n] + [f + d for f in N[n] for d in ('zinho', 'zinha')]
        rx = re.compile(r'(?<!\w)((?:[A-ZÁÉÍÓÚ]-)*)(' + '|'.join(map(re.escape, sorted(formas, key=len, reverse=True))) + r')(?![\w-])')
        achados = list(rx.finditer(pt))
        if not achados: flag.append('sem nome no PT: ' + n); continue
        if len(set(hs)) == 1: seq = [hs[0]] * len(achados)
        elif len(achados) == len(hs): seq = hs
        else: flag.append('mistura: ' + n); continue
        for m, h in reversed(list(zip(achados, seq))):
            if h is None: continue
            f = m.group(2)
            if f in ('Kagarizinha', 'Akaninha'): forma = N[n][0]
            elif f not in N[n] and f[:-5] in N[n]: forma = f[:-5]          # Kotarouzinho -> Kotarou(-chan)
            else: forma = f
            gag = m.group(1)
            ini = m.start(); antes = pt[:ini]
            if TIRA.get(h):
                mm = re.search('(' + TIRA[h] + r')$', antes)
                if mm:
                    ini = mm.start()
            novo = gag + forma + '-' + h
            pt = pt[:ini] + novo + pt[m.end():]
    return pt, flag

if __name__ == '__main__':
    jp = {}
    for f in glob.glob(BASE + '/lotes/*.txt'):
        for l in open(f, encoding='utf-8'):
            p = l.rstrip('\n').split('|')
            if len(p) >= 4: jp[p[0]] = p[2]
    mud = 0; flags = []; rel = []
    for f in sorted(glob.glob(BASE + '/pt/*.txt')):
        L = open(f, encoding='utf-8').read().split('\n'); alt = False
        for i, l in enumerate(L):
            if '|' not in l: continue
            k, t = l.split('|', 1)
            j = jp.get(k, '')
            if not re.search('(' + '|'.join(HON) + ')', j): continue
            occ = ocorrencias_jp(j)
            if not any(h for _, h in occ): continue
            novo, fl = aplica(t, occ)
            if fl: flags.append((k, j, t, fl))
            if novo != t:
                rel.append((k, j, t, novo)); L[i] = k + '|' + novo; alt = True; mud += 1
        if alt and '--aplica' in sys.argv: open(f, 'w', encoding='utf-8').write('\n'.join(L))
    with open(BASE + '/../analise/honorificos_mudancas.txt', 'w', encoding='utf-8') as o:
        for k, j, a, b in rel: o.write('%s\n  JP %s\n  DE %s\n  PARA %s\n' % (k, j, a, b))
    with open(BASE + '/../analise/honorificos_revisar.txt', 'w', encoding='utf-8') as o:
        for k, j, t, fl in flags: o.write('%s | %s\n  JP %s\n  PT %s\n' % (k, '; '.join(fl), j, t))
    print('falas alteradas', mud, 'para revisar', len(flags), '(aplicado)' if '--aplica' in sys.argv else '(só relatório)')

# 2ª passada: o PT de uma vaga às vezes traz a frase japonesa da vaga vizinha (texto redistribuído pelas vagas do EN).
def passada2(aplicar=False, J=3):
    import glob
    jp = {}; ordem = collections.defaultdict(list)
    for f in glob.glob(BASE + '/lotes/*.txt'):
        for l in open(f, encoding='utf-8'):
            p = l.rstrip('\n').split('|')
            if len(p) >= 4:
                jp[p[0]] = p[2]; cena, n = p[0].rsplit(':', 1); ordem[cena].append(int(n))
    for c in ordem: ordem[c].sort()
    pos = {}
    for c, ns in ordem.items():
        for i, n in enumerate(ns): pos['%s:%d' % (c, n)] = (c, i)
    rel = []
    for f in sorted(glob.glob(BASE + '/pt/*.txt')):
        L = open(f, encoding='utf-8').read().split('\n'); alt = False
        for li, l in enumerate(L):
            if '|' not in l: continue
            k, t = l.split('|', 1)
            if k not in pos: continue
            c, i = pos[k]; ns = ordem[c]
            viz = [jp['%s:%d' % (c, ns[x])] for x in range(max(0, i - J), min(len(ns), i + J + 1))]
            occ_s = ocorrencias_jp(jp[k]); nomes_s = {n for n, _ in occ_s}
            occ_v = [o for v in viz for o in ocorrencias_jp(v)]
            por = collections.defaultdict(set)
            for n, h in occ_v: por[n].add(h)
            novo = t
            for n, hs in por.items():
                if n in nomes_s or None in hs or len(hs) != 1: continue
                novo2, fl = aplica(novo, [(n, next(iter(hs)))])
                novo = novo2
            if novo != t:
                rel.append((k, t, novo)); L[li] = k + '|' + novo; alt = True
        if alt and aplicar: open(f, 'w', encoding='utf-8').write('\n'.join(L))
    with open(BASE + '/../analise/honorificos_passada2.txt', 'w', encoding='utf-8') as o:
        for k, a, b in rel: o.write('%s\n  DE %s\n  PARA %s\n' % (k, a, b))
    print('passada 2:', len(rel), 'falas', '(aplicado)' if aplicar else '(relatório)')
