import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Dicas do mapa (mp_hint00): pílula alinhada à direita, largura refeita para o texto em PT
import sys, numpy as np, caixa as K, folha
from PIL import Image
T = {'mp_hint00': [('Zoom in/out of the map', 'Ampliar/reduzir o mapa'), ('Enable/disable scroll inertia', 'Ativar/desativar a inércia'),
                   ('Show/hide onscreen arrows', 'Mostrar/ocultar as setas'), ('Invert movement direction', 'Tipo de rolagem das setas'),
                   ('Display help', 'Mostrar a ajuda'), ('Move to destination', 'Ir ao destino'),
                   ('Start/stop message skip', 'Pular mensagens: avança/para')]}
def perfil(O, L, R):
    P = np.zeros((O.shape[0], 4), np.float32)
    for y in range(O.shape[0]):
        seg = O[y, L + 14:R - 26].reshape(-1, 4).astype(np.int32)
        lum = seg[:, :3].mean(1); bom = seg[(lum > 50) & (lum < 160)]
        if len(bom) > 0.25 * len(seg): seg = bom
        c, n = np.unique(seg, axis=0, return_counts=True); P[y] = c[n.argmax()]
    return P
def igual(c, P): return np.mean(np.abs(c - P).max(-1) < 12) > 0.92
def tampas(O, L, R, capR, P):
    O = O.copy(); H = O.shape[0]
    for x0, x1 in ((L, L + 10), (capR, R)):
        blk = O[3:H - 3, x0:x1]; lum = blk[..., :3].mean(-1)
        m = lum > 165; m2 = m.copy(); m2[1:] |= m[:-1]; m2[:-1] |= m[1:]; m2[:, 1:] |= m[:, :-1]; m2[:, :-1] |= m[:, 1:]
        m2 &= blk[..., 3] > 150
        Pb = np.repeat(P[3:H - 3, None], x1 - x0, 1); blk[m2] = Pb[m2]
    return O
def pilula(O, L, R, capR, novoL):
    H, W = O.shape[:2]; A = np.zeros_like(O); P = perfil(O, L, R); O = tampas(O, L, R, capR, P)
    A[:, novoL:novoL + 10] = O[:, L:L + 10]
    A[:, novoL + 10:capR] = P[:, None]
    A[:, capR:] = O[:, capR:]
    return A
rows = []
for n, tt in T.items():
    Q = K.quadros(n)
    for i, (reg, q) in enumerate(Q):
        en, pt = tt[i]
        O = np.asarray(q.convert('RGBA')).astype(np.float32); H, W = O.shape[:2]
        cols = np.where(O[..., 3].max(0) > 30)[0]; L, R = cols.min(), cols.max() + 1
        P = perfil(O, L, R)
        # capR: início do bloco final (tampa + seta) = primeira coluna à direita do texto que já não é perfil
        capR = R - 24
        Tm = pilula(O, L, R, capR, L)
        aj = K.ajusta(q, Tm, en, 'esq', fontes=('ss3b',), tams=(18,), sxs=(0.85, 0.9), zona=(L + 4, capR, 0, H))
        gL = aj['ref'][0] - L
        M, dx, dy = K.posiciona(en, aj['geo'], aj['ref'], 'esq'); xs = np.where((M > 0.4).any(0))[0]
        gR = capR - (aj['ref'][0] + xs.max() - xs.min() + 1)
        fn, tam, sx, trk = aj['geo']; s2 = sx
        while True:
            M, dx, dy = K.posiciona(pt, (fn, tam, s2, trk), (0, aj['ref'][1]), 'esq'); xs = np.where((M > 0.4).any(0))[0]; w = xs.max() - xs.min() + 1
            novoL = capR - gR - w - gL
            if novoL >= 1 or s2 < 0.7: break
            s2 -= 0.02
        novoL = max(1, int(round(novoL)))
        Tm2 = pilula(O, L, R, capR, novoL)
        aj2 = dict(aj); aj2['ref'] = (novoL + gL, aj['ref'][1]); aj2['geo'] = (fn, tam, s2, trk)
        im, _ = K.desenha(q, Tm2, pt, aj2)
        im.save(K.OUT + '%s__%d.png' % (n, i)); rows.append([q, K.img(aj['en']), im])
        print(n, i, aj['geo'], round(s2, 2), aj['r'], aj['g'], aj['k'], round(aj['err'], 1), L, capR, R, novoL)
folha.folha(rows, (RAIZ + r'/imagens/zoom/dica.png'), esc=2)
