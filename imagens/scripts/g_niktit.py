import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Título do diário (ef_sz_nik_title00): 中津静流の日記 -> "Diário de Nakatsu Sizuru" (branco com contorno escuro fino)
import numpy as np, caixa as K, texto
from PIL import Image
q = K.quadros('ef_sz_nik_title00')[0][1]; O = np.asarray(q.convert('RGBA')).astype(np.float32); H, W = O.shape[:2]
A = O[..., 3] > 100; ys, xs = np.where(A); cx = (xs.min() + xs.max() + 1) / 2
EN = "Nakatsu Sizuru's Diary"; best = None
for fn in ('segoesb', 'ss3sb', 'segoe'):
    for tam in range(16, 30):
        for sx in np.arange(0.8, 1.06, 0.025):
            M, _ = texto.mascara(EN, fn, tam, sx); D = texto.dilata(M, 1) > 0.4; my, mx = np.where(D)
            e = abs(mx.max() - mx.min() + 1 - (xs.max() - xs.min() + 1)) + 2 * abs(my.max() - my.min() + 1 - (ys.max() - ys.min() + 1))
            if best is None or e < best[0]: best = (e, fn, tam, sx)
_, fn, tam, sx = best; print(best)
bEN = ys.max() + 1  # sem descendentes em "Nakatsu Sizuru's Diary" exceto y
def poe(t):
    M, _ = texto.mascara(t, fn, tam, sx); b = K._base(M); mxs = np.where((M > 0.3).any(0))[0]
    Men, _ = texto.mascara(EN, fn, tam, sx); be = K._base(Men); my = np.where((texto.dilata(Men, 1) > 0.4).any(1))[0]
    dy = ys.min() - my.min()   # topo do inglês -> mesma linha de base para o PT
    Z = K.no_quadro(M, H, W, int(round(cx - (mxs.min() + mxs.max() + 1) / 2)), dy)
    return K.compoe(np.zeros_like(O), Z, np.array([245., 245, 245]), np.array([0., 0, 0]), 1, 0.5, 0.9)
en = K.img(poe(EN)); im = K.img(poe('Diário de Nakatsu Sizuru')); im.save(K.OUT + 'ef_sz_nik_title00.png')
x0, y0, x1, y1 = xs.min() - 60, ys.min() - 10, xs.max() + 60, ys.max() + 10
c = Image.new('RGBA', (x1 - x0, (y1 - y0) * 3), 'white')
for j, x in enumerate((q, en, im)): c.alpha_composite(x.convert('RGBA').crop((x0, y0, x1, y1)), (0, j * (y1 - y0)))
c.resize((c.width * 3, c.height * 3)).save((RAIZ + r'/imagens/zoom/niktit.png'))
