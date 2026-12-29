import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Aberturas em fatias de 33 px: cada linha de texto ocupa S quadros seguidos (pra: 32, prc: 37).
import sys, numpy as np, caixa as K, texto, folha
sys.path.insert(0, (RAIZ + r'/imagens')); import textos_prologo as TP
from PIL import Image
def tira(Q, k, S):
    o = Image.new('RGBA', (S * 33, 80), (0, 0, 0, 0))
    for i in range(S): o.alpha_composite(Q[k * S + i][1].convert('RGBA'), (i * 33, 0))
    return o
def corta(im, n, k, S):
    for i in range(S): im.crop((i * 33, 0, i * 33 + 33, 80)).save(K.OUT + '%s__%d.png' % (n, k * S + i))
FONTES = ('ss3',)
def calibra(Q, S, k, en, fontes=None, **kw):
    q = tira(Q, k, S); Tm = np.zeros((80, S * 33, 4), np.float32)
    return K.ajusta(q, Tm, en, 'esq', fontes=fontes or FONTES, tams=range(34, 46), sxs=(0.72, 0.75, 0.78, 0.81, 0.84, 0.87, 0.9), tracks=(-2, -1.5, -1, -0.5), **kw)
def sombra_fit(q, aj):
    # prc: sombra escura deslocada; ajusta direto sobre o miolo branco da própria imagem inglesa
    O = np.asarray(q.convert('RGBA')).astype(np.float32); al = O[..., 3] / 255
    core = ((O[..., 3] > 250) & (O[..., :3].min(-1) > 245)).astype(np.float32)
    best = None
    for ox in range(-1, 6):
        for oy in range(-1, 6):
            Cs = np.roll(core, (oy, ox), (0, 1))
            for g in (0.6, 1, 1.5, 2, 2.5, 3):
                B = texto.borra(Cs, g)
                for k in (0.4, 0.6, 0.8, 1, 1.3, 1.6, 2, 3):
                    m = np.maximum(core, np.clip(B * k, 0, 1)); e = np.abs(m - al).mean()
                    if best is None or e < best[0]: best = (e, ox, oy, g, k)
    return best
def poe(aj, pt, S, sombra=None):
    W = S * 33; Tm = np.zeros((80, W, 4), np.float32); larg = W - aj['ref'][0] - 8
    fn, tam, sx, trk = aj['geo']; s2 = sx
    while True:
        M, dx, dy = K.posiciona(pt, (fn, tam, s2, trk), aj['ref'], 'esq'); xs = np.where((M > 0.4).any(0))[0]
        if xs.max() - xs.min() + 1 <= larg or s2 < 0.6: break
        s2 -= 0.01
    Z = K.no_quadro(M, 80, W, dx + aj['dd'][0], dy + aj['dd'][1])
    if sombra is None: R = K.compoe(Tm, Z, aj['cf'], aj['ch'], aj['r'], aj['g'], aj['k'])
    else:
        _, ox, oy, g, k = sombra; Hh = np.clip(texto.borra(np.roll(Z, (oy, ox), (0, 1)), g) * k, 0, 1)[..., None]
        R = Tm.copy(); R[..., 3:] = 255 * Hh; Mm = Z[..., None]; R[..., :3] = R[..., :3] * (1 - Mm) + aj['cf'] * Mm; R[..., 3:] = R[..., 3:] * (1 - Mm) + 255 * Mm
    return K.img(R), round(s2 / sx, 3)
EN_PRA1 = 'I thought my pockets were full of happiness, but it turned out they were empty.'
EN_PRC1 = 'The road is littered with rocks, roughly the size of a child\u2019s head.'
rows = []; EN_REC = {}
for n, S, PT, en1, k1 in (('ef_ev_pra_moji00', 32, TP.PRA, EN_PRA1, 1), ('ef_ev_pra_moji01', 32, TP.PRA, EN_PRA1, 1), ('ef_ev_prc_moji00', 37, TP.PRC, EN_PRC1, 1)):
    Q = K.quadros(n); L = len(Q) // S
    if n.endswith('01'):
        aj = calibra(Q, S, k1, en1, geo=AJ0['geo'], nucleo=lambda O: (O[..., 3] > 250) & (O[..., :3].min(-1) > 200))   # mesma letra, versão escura
    else:
        aj = calibra(Q, S, k1, en1, fontes=('ss3', 'ss3sb') if 'prc' in n else None, nucleo=lambda O: (O[..., 3] > 250) & (O[..., :3].min(-1) > 245))
        if 'pra' in n: AJ0 = aj
    sombra = sombra_fit(tira(Q, k1, S), aj) if 'prc' in n else None
    EN_REC[n] = (tira(Q, k1, S), K.img(aj['en']))
    print(n, aj['geo'], aj['ref'], round(aj['err'], 1), aj['cf'].round(), aj['ch'].round(), aj['r'], aj['g'], aj['k'], sombra)
    for k in range(L):
        q = tira(Q, k, S)
        if not q.getbbox() or k >= len(PT): corta(q, n, k, S); continue
        # posição de cada linha: mesma esquerda/base da linha inglesa daquela fatia
        a2 = dict(aj); A = np.asarray(q)[..., 3] > 100; xs = np.where(A.any(0))[0]
        im, enc = poe(a2, PT[k], S, sombra); corta(im, n, k, S)
        if enc < 0.97: print('  linha %d apertada: %.3f' % (k, enc))
        if n != 'ef_ev_pra_moji01': rows.append((q, im))
def f(x):
    b = Image.new('RGBA', x.size, (70, 70, 70, 255)); b.alpha_composite(x); return b
for s in range(0, len(rows), 10):
    ch = rows[s:s + 10]; Wd = max(a.width for a, _ in ch); o = Image.new('RGB', (Wd, len(ch) * 124), (150, 0, 0))
    for j, (a, b) in enumerate(ch): o.paste(f(a).crop((0, 10, a.width, 70)), (0, j * 124)); o.paste(f(b).crop((0, 10, b.width, 70)), (0, j * 124 + 62))
    o.save((RAIZ + r'/imagens/zoom/pro_pt_%d.png') % (s // 10))

o = Image.new('RGB', (1221, 124 * 3), (150, 0, 0))
for j, (n, (a, b)) in enumerate(EN_REC.items()):
    o.paste(f(a).crop((0, 10, a.width, 70)), (0, j * 124)); o.paste(f(b).crop((0, 10, b.width, 70)), (0, j * 124 + 62))
o.save((RAIZ + r'/imagens/zoom/pro_rec.png'))
