import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Diário da Sizuru (ef_sz_nik_moji00-50): letra de mão (Ink Free) branca com contorno escuro, na posição de cada linha do inglês.
import sys, numpy as np, caixa as K, folha, texto, os
sys.path.insert(0, (RAIZ + r'/imagens')); import textos_diario as TD
from PIL import Image
FN, CF, CH = 'ink', np.array([240., 240, 240]), np.array([0., 0, 0])
XMAX = 1185; PITCH = 41; TRK = 1.5
def calib():
    q = K.quadros('ef_sz_nik_moji00')[0][1]; A = np.asarray(q.convert('RGBA'))[..., 3] > 100
    ys, xs = np.where(A); w = xs.max() - xs.min() + 1; h = ys.max() - ys.min() + 1
    t = "There was a blank space in this notebook, so I'll keep a diary."; best = None
    for tam in range(22, 36):
        for sx in np.arange(0.6, 1.01, 0.02):
            M, _ = texto.mascara(t, FN, tam, sx, TRK); D = texto.dilata(M, 1.5) > 0.4; my, mx = np.where(D)
            e = abs(mx.max() - mx.min() + 1 - w) + 2 * abs(my.max() - my.min() + 1 - h)
            if best is None or e < best[0]: best = (e, tam, sx)
    print('calib', best, w, h); return best[1], best[2]
TAM, SX = calib(); TAM, SX = 29, 0.74
def base_en(A, y0):
    seg = A[y0:y0 + 36]; rows = seg.sum(1); ok = [i for i, v in enumerate(rows) if v >= rows.max() * 0.3]; return y0 + max(ok) + 1
def quebra(t, x0):
    ws = t.split(' '); out = []; cur = ''
    for w in ws:
        c = (cur + ' ' + w).strip(); M, _ = texto.mascara(c, FN, TAM, SX, TRK)
        if cur and x0 + M.shape[1] > XMAX: out.append(cur); cur = w
        else: cur = c
    out.append(cur); return out
rows = []
nomes = sorted(f[:-4] for f in os.listdir(K.G) if f.startswith('ef_sz_nik_moji'))
for n in nomes:
    for i, (r, q) in enumerate(K.quadros(n)):
        k = '%s.%d' % (n[-2:], i); pt = TD.D[k]
        if pt is None: q.save(K.OUT + '%s__%d.png' % (n, i)); continue
        O = np.asarray(q.convert('RGBA')).astype(np.float32); H, W = O.shape[:2]; A = O[..., 3] > 100
        ys, xs = np.where(A); x0, y0 = xs.min(), ys.min()
        if n == 'ef_sz_nik_moji04' and i == 7:   # quadro alto (tem um ponto solto): usa a linha de texto de baixo
            yy = np.where(A[:, :600].any(1))[0]; y0 = yy[yy > 300].min() if (yy > 300).any() else y0
        b = base_en(A, y0)
        Z = np.zeros((H, W), np.float32)
        for j, l in enumerate(quebra(pt, x0)):
            M, _ = texto.mascara(l, FN, TAM, SX, TRK); mb = K._base(texto.mascara(l.replace('É', 'E'), FN, TAM, SX, TRK)[0])
            mx = np.where((M > 0.3).any(0))[0].min()
            Z = np.maximum(Z, K.no_quadro(M, H, W, x0 - mx, b + j * PITCH - mb))
        R = K.compoe(np.zeros_like(O), Z, CF, CH, 1, 0.5, 0.85)
        im = K.img(R); im.save(K.OUT + '%s__%d.png' % (n, i))
        if len(rows) < 400: rows.append((q, im))
print('feito')
def crop2(q, im):
    bb = q.getbbox(); bb2 = im.getbbox(); x0 = min(bb[0], bb2[0]); y0 = min(bb[1], bb2[1]); x1 = max(bb[2], bb2[2]); y1 = max(bb[3], bb2[3])
    a = Image.new('RGBA', (x1 - x0, (y1 - y0) * 2 + 4), (255, 255, 255, 255)); a.alpha_composite(q.convert('RGBA').crop((x0, y0, x1, y1)), (0, 0)); a.alpha_composite(im.crop((x0, y0, x1, y1)), (0, y1 - y0 + 4)); return a
cs = [crop2(*r) for r in rows]
for s in range(0, len(cs), 14):
    ch = cs[s:s + 14]; Wd = max(c.width for c in ch); Hd = sum(c.height + 6 for c in ch); o = Image.new('RGB', (Wd, Hd), (190, 190, 190)); y = 0
    for c in ch: o.paste(c, (0, y)); y += c.height + 6
    o.save((RAIZ + r'/imagens/zoom/dia_pt_%02d.png') % (s // 14))
