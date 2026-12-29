import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# mn_mw_cfm_label00: 7 perguntas em pílula azul (texto branco com contorno azul-escuro)
import sys, os
sys.path.insert(0, (RAIZ + r'/ferramentas')); sys.path.insert(0, (RAIZ + r'/imagens'))
import g00, numpy as np, texto, linhas, folha, textos_img as T, g_pilulas as P
from PIL import Image
G = (RAIZ + '/backup/g00'); OUT = (RAIZ + r'/imagens/pt/')
n = 'mn_mw_cfm_label00'; Q = g00.quadros(os.path.join(G, n + '.g00'))
Tm = P.molde(Q[1][1], 40)
rows = []
for i, (reg, q) in enumerate(Q):
    en, pt = T.QUADROS[n][i]
    O = np.asarray(q.convert('RGBA')).astype(np.float32)
    cal = texto.calibra(q, en, fontes=('segoesb',), tams=(20, 21), sxs=(0.85, 0.9, 0.95, 1.0, 1.05),
                        alvo=lambda O: linhas.claro(O, 225), tracks=(0, 0.5, 1.0), tol=0.05)
    _, fn, tam, sx, r, pit, trk, pe = cal
    core = linhas.claro(O, 225); cy, cx = np.where(core)
    crow = core.sum(1); bo = max(k for k, v in enumerate(crow) if v >= crow.max() * 0.3) + 1
    ref = ((cx.min() + cx.max() + 1) / 2, bo)
    best = None
    for rr in (1, 1.5, 2):
        for dd in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            dx, dy = P.centro(q, en, (fn, tam, trk), sx, ref); M = P.mascara_no(q, en, (fn, tam, trk), sx, dx + dd[0], dy + dd[1])
            D = np.clip(texto.dilata(M, rr), 0, 1)
            ring = (D > 0.7) & (M < 0.1)
            co = np.median(O[ring][:, :3], 0)
            R = P.compoe(Tm, D, co, co, 1, 0); R = P.compoe(R, M, np.array([255., 255., 255.]), co, 1, 0); R[..., 3] = Tm[..., 3] * (1 - D) + 255 * D
            e = float(np.abs(R[..., :3] * R[..., 3:] / 255 - O[..., :3] * O[..., 3:] / 255).mean() + np.abs(R[..., 3] - O[..., 3]).mean())
            if best is None or e < best[0]: best = (e, rr, dd, co, R)
    e, rr, dd, co, Re = best
    s2 = sx
    while True:
        M0, _ = texto.mascara(pt, fn, tam, s2, trk); xs = np.where((M0 > 0.4).any(0))[0]
        if xs.max() - xs.min() + 1 <= q.width - 34 or s2 < 0.7: break
        s2 -= 0.02
    dx, dy = P.centro(q, pt, (fn, tam, trk), s2, ref); M = P.mascara_no(q, pt, (fn, tam, trk), s2, dx + dd[0], dy + dd[1])
    D = np.clip(texto.dilata(M, rr), 0, 1)
    R = P.compoe(Tm, D, co, co, 1, 0); R = P.compoe(R, M, np.array([255., 255., 255.]), co, 1, 0); R[..., 3] = Tm[..., 3] * (1 - D) + 255 * D
    img = Image.fromarray(np.clip(R, 0, 255).astype(np.uint8), 'RGBA'); img.save(OUT + '%s__%d.png' % (n, i))
    rows.append([q, Image.fromarray(np.clip(Re, 0, 255).astype(np.uint8), 'RGBA'), img]); print(i, fn, tam, sx, trk, rr, round(e, 1), round(s2, 2))
folha.folha(rows, (RAIZ + r'/imagens/zoom/cfm.png'), esc=2)
