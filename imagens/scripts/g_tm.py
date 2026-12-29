import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Lista do reprodutor: mn_ex_mm_tm_item_bgmNNN (pílula rosa, título à esquerda) — só os títulos que o JP tem em japonês
import sys, os, itertools
sys.path.insert(0, (RAIZ + r'/ferramentas')); sys.path.insert(0, (RAIZ + r'/imagens'))
import g00, numpy as np, texto, folha, textos_img as T, g_pilulas as P
from PIL import Image
G = (RAIZ + '/backup/g00'); OUT = (RAIZ + r'/imagens/pt/')
def esq(q, txt, p, sx, ref):
    M, _ = texto.mascara(txt, p[0], p[1], sx, p[2]); xs = np.where((M > 0.4).any(0))[0]
    rows = (M > 0.4).sum(1); base = max(i for i, v in enumerate(rows) if v >= rows.max() * 0.3) + 1
    return ref[0] - xs.min(), ref[1] - base
CG = np.array([187., 110., 127.])
def halo(Tm, M, r, kk):
    H = np.clip(texto.borra(texto.dilata(M, r), 1) * kk, 0, 1)[..., None]
    R = Tm.copy(); R[..., :3] = R[..., :3] * (1 - H) + CG * H; R[..., 3:] = R[..., 3:] * (1 - H) + 255 * H
    Mm = M[..., None]; R[..., :3] = R[..., :3] * (1 - Mm) + 255 * Mm
    return R
rows = []; geo = None
for k, pt in sorted(T.MUSICAS.items()):
    n = 'mn_ex_mm_tm_item_bgm%03d' % k; Q = g00.quadros(os.path.join(G, n + '.g00'))
    en = T.BGM[k][0]
    for i, (reg, q) in enumerate(Q):
        O = np.asarray(q.convert('RGBA')).astype(np.float32)
        Tm = P.molde(q, q.width - 24)
        D = np.abs(O[..., :3] - Tm[..., :3]).max(-1); core = D > D.max() * 0.6; cy, cx = np.where(core)
        crow = core.sum(1); bo = max(j for j, v in enumerate(crow) if v >= crow.max() * 0.3) + 1
        ref = (cx.min(), bo)
        best = None
        combos = [geo] if geo else itertools.product(('ss3sb', 'segoesb', 'ss3', 'segoe'), range(13, 18), (0.9, 0.95, 1.0, 1.05), (0, 0.5, 1.0, 1.5))
        for fn, tam, sx, trk in combos:
            for dd in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if geo else ((0, 0),):
                dx, dy = esq(q, en, (fn, tam, trk), sx, ref); M = P.mascara_no(q, en, (fn, tam, trk), sx, dx + dd[0], dy + dd[1])
                if M.sum() < 5: continue
                for r, kk in itertools.product((2, 3, 4) if geo else (3,), (1.5, 2.5, 4) if geo else (2.5,)):
                    R = halo(Tm, M, r, kk)
                    e = float(np.abs(R[..., :3] * R[..., 3:] / 255 - O[..., :3] * O[..., 3:] / 255).mean() + np.abs(R[..., 3] - O[..., 3]).mean())
                    if best is None or e < best[0]: best = (e, (fn, tam, sx, trk), dd, None, None, r, kk, R)
        e, gg, dd, cf, cg, g, sg, Re = best
        if geo is None: geo = gg; print('geo', geo)
        fn, tam, sx, trk = gg; s2 = sx
        while True:
            M0, _ = texto.mascara(pt, fn, tam, s2, trk); xs = np.where((M0 > 0.4).any(0))[0]
            if ref[0] + xs.max() - xs.min() <= q.width - 22 or s2 < 0.7: break
            s2 -= 0.02
        dx, dy = esq(q, pt, (fn, tam, trk), s2, ref); M = P.mascara_no(q, pt, (fn, tam, trk), s2, dx + dd[0], dy + dd[1])
        R = halo(Tm, M, g, sg)
        img = Image.fromarray(np.clip(R, 0, 255).astype(np.uint8), 'RGBA'); img.save(OUT + '%s__%d.png' % (n, i))
        rows.append([q, Image.fromarray(np.clip(Re, 0, 255).astype(np.uint8), 'RGBA'), img]); print(n, i, round(e, 1), g, sg)
folha.folha(rows, (RAIZ + r'/imagens/zoom/tm.png'), esc=1)
