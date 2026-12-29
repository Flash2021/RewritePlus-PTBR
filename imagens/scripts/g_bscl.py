import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# bs_cl_a0281: JP 乙月杯日(・人・) / EN Boobs (・人・) -> PT Peitos (・人・). Mantém o (・人・) original.
import numpy as np, caixa as K, texto
from PIL import Image
texto.FONTES['timesbi'] = 'C:/Windows/Fonts/timesbi.ttf'
q = K.quadros('bs_cl_a0281')[0][1].convert('RGBA'); O = np.asarray(q).astype(np.float32); H, W = O.shape[:2]
A = O[..., 3] > 60; cols = A.any(0); xs = np.where(cols)[0]
# fim de "Boobs": primeira coluna vazia larga depois do texto
x = xs.min(); gap = 0
while x < W:
    gap = gap + 1 if not cols[x] else 0
    if gap >= 8: break
    x += 1
xb1 = x - gap + 1; ys = np.where(A[:, :xb1].any(1))[0]; yb0, yb1 = ys.min(), ys.max() + 1; xb0 = xs.min()
print('Boobs em', xb0, xb1, yb0, yb1)
best = None
for tam in range(50, 90):
    for sx in np.arange(0.7, 1.16, 0.01):
        M, _ = texto.mascara('Boobs', 'timesbi', tam, sx); my, mx = np.where(M > 0.4)
        e = abs(mx.max() - mx.min() + 1 - (xb1 - xb0)) + 2 * abs(my.max() - my.min() + 1 - (yb1 - yb0))
        if best is None or e < best[0]: best = (e, tam, sx)
_, tam, sx = best; print('calib', best)
cor = np.median(O[..., :3][(O[..., 3] > 250) & (np.arange(W)[None, :] < xb1)], 0)
R = O.copy(); R[:, :xb1 + 2] = 0
Mb, _ = texto.mascara('Boobs', 'timesbi', tam, sx); bB = K._base(Mb)
M, _ = texto.mascara('Peitos', 'timesbi', tam, sx); b = K._base(M); mx = np.where((M > 0.3).any(0))[0]
basey = yb1 - (np.where(Mb > 0.4)[0].max() + 1 - bB) if False else None
# base do "Boobs": a linha inferior do B/o (sem descendentes) = yb1
dx = xb1 - (mx.max() + 1)   # alinha pela direita (mesmo espaço antes do parêntese)
if dx + mx.min() < 2: print('não cabe à esquerda', dx + mx.min())
Z = K.no_quadro(M, H, W, dx, yb1 - b)
Mm = Z[..., None]; R[..., :3] = R[..., :3] * (1 - Mm) + cor * Mm; R[..., 3:] = np.maximum(R[..., 3:], 255 * Mm)
im = K.img(R); im.save(K.OUT + 'bs_cl_a0281.png')
o = Image.new('RGBA', (W, H * 2), 'white'); o.alpha_composite(q, (0, 0)); o.alpha_composite(im, (0, H)); o.resize((W * 2, H * 4)).save((RAIZ + r'/imagens/zoom/bs_pt.png'))
