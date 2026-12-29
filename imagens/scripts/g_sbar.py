import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Barras de ajuste (mn_cfe_com_sbar*): "slow/fast" -> "lento/rápido", "Opacity" -> "Opacidade"
import sys, numpy as np, caixa as K, folha
from PIL import Image
E, C = 'esq', 'centro'
SPEC = {
 'mn_cfe_com_sbar01a': [((20, 16, 44, 25), 'slow', 'lento', E, 30), ((279, 16, 300, 25), 'fast', 'rápido', C, 34)],
 'mn_cfe_com_sbar11a': [((21, 16, 45, 25), 'slow', 'lento', E, 30), ((218, 16, 239, 25), 'fast', 'rápido', C, 34)],
 'mp_su_logo00': [((135, 42, 199, 57), 'Japan', 'Japão', E, 60)],
 'mn_cfe_com_sbar03a': [((14, 129, 71, 151), 'Opacity', 'Opacidade', E, 54)],
}
def limpa(a, x0, y0, x1, y1, viz=60, src=None):
    W = a.shape[1]
    for y in range(y0, y1):
        if src == 'transp': a[y, x0:x1] = 0; continue
        seg = (a[y, src[0]:src[1]] if src else np.concatenate([a[y, max(0, x0 - viz):x0], a[y, x1:min(W, x1 + viz)]])).reshape(-1, 4).astype(np.int32)
        cor, cnt = np.unique(seg, axis=0, return_counts=True); a[y, x0:x1] = cor[cnt.argmax()]
rows = []
for n in (sys.argv[1:] or SPEC):
    q = K.quadros(n)[0][1].convert('RGBA'); O = np.asarray(q).astype(np.float32); A = O.copy()
    for (x0, y0, x1, y1), en, *_ in SPEC[n]: limpa(A, x0, y0, x1, y1, src=(4, 13) if en == 'Opacity' else ('transp' if en == 'Japan' else None))
    out = A.copy()
    for (x0, y0, x1, y1), en, pt, al, lg in SPEC[n]:
        if en == 'Opacity':
            aj = K.ajusta(q, A.copy(), en, al, fontes=('ss3sb', 'segoesb', 'ss3b', 'segoeb'), tams=range(14, 24), claro=False,
                          nucleo=lambda O: O[..., :3].mean(-1) < 100, zona=(x0, x1, y0, y1))
        else:
            aj = K.ajusta(q, A.copy(), en, al, fontes=('segoeb', 'ss3b', 'timesb', 'georgiab', 'segoesb'), tams=range(8, 18),
                          sxs=(0.8, 0.85, 0.9, 0.95, 1.0, 1.05), tracks=(0, 0.5, 1.0), zona=(x0, x1, y0, y1))
        if en == 'Opacity': g = list(aj['geo']); g[1] -= 1; aj['geo'] = tuple(g)
        im, s2 = K.desenha(q, A.copy(), pt, aj, lg)
        im = np.asarray(im).astype(np.float32); d = np.abs(im - A).max(-1) > 0; out[d] = im[d]
        print(n, en, aj['geo'], aj['r'], aj['g'], aj['k'], round(aj['err'], 1), round(s2, 2))
    K.img(out).save(K.OUT + n + '.png'); rows.append([q, K.img(out)])
folha.folha(rows, (RAIZ + r'/imagens/zoom/sbar_pt.png'), esc=3)
