import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# ef_ak_oppai_moji05-08: JP お・っ・ぱ・い / EN B・O・O・B -> PT T・E・T・A (letras brancas com brilho colorido)
import numpy as np, caixa as K, texto, folha
from PIL import Image, ImageFilter
LET = {5: 'T', 6: 'E', 7: 'T', 8: 'A'}
def dist(m, n=26):
    # distância euclidiana real até o miolo (imagem 64x64: força bruta)
    ys, xs = np.nonzero(m); H, W = m.shape; gy, gx = np.mgrid[0:H, 0:W]
    d = np.sqrt((gy.reshape(-1, 1) - ys[None]) ** 2 + (gx.reshape(-1, 1) - xs[None]) ** 2).min(1).reshape(H, W)
    return d
def blur(a, s): return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(float(s)))).astype(np.float32) / 255
rows = []
for k, L in LET.items():
    n = 'ef_ak_oppai_moji0%d' % k; q = K.quadros(n)[0][1].convert('RGBA'); O = np.asarray(q).astype(np.float32)
    al = O[..., 3] / 255; lum = O[..., :3].min(-1)
    core = ((al > 0.95) & (lum > 225)).astype(np.float32)
    ys, xs = np.where(core > 0); ch = ys.max() - ys.min() + 1; cw = xs.max() - xs.min() + 1; cy = (ys.min() + ys.max() + 1) / 2; cx = (xs.min() + xs.max() + 1) / 2
    # perfil do brilho do inglês: alfa e cor médios por distância (em px) do miolo branco
    Dm = dist(core > 0); prof = []
    for d in range(0, 26):
        sel = (Dm > d - 0.5) & (Dm <= d + 0.5) & (Dm > 0)
        if sel.sum() == 0: prof.append((0.0, np.zeros(3))); continue
        w = al[sel]; c = (O[..., :3][sel] * w[:, None]).sum(0) / max(w.sum(), 1e-6)
        prof.append((float(w.mean()), c))
    PA = np.array([w for w, _ in prof]); PC = np.array([c for _, c in prof])
    # letra PT: Segoe UI Black/Bold, mesma altura do miolo do inglês
    M, _ = texto.mascara(L, 'segoeb', 60, 1.0); yy, xx = np.where(M > 0.5); M = M[yy.min():yy.max() + 1, xx.min():xx.max() + 1]
    sc = ch / M.shape[0]; im = Image.fromarray((M * 255).astype(np.uint8), 'L').resize((max(1, round(M.shape[1] * sc * 1.05)), ch), Image.LANCZOS)
    P = np.zeros(al.shape, np.float32); a = np.asarray(im).astype(np.float32) / 255
    py = int(round(cy - a.shape[0] / 2)); px = int(round(cx - a.shape[1] / 2)); P[py:py + a.shape[0], px:px + a.shape[1]] = a
    Dp = dist(P > 0.5); fora = P <= 0.5
    A = np.interp(Dp, np.arange(26), PA); rgb = np.stack([np.interp(Dp, np.arange(26), PC[:, i]) for i in range(3)], -1)
    A[~fora] = 1; rgb[~fora] = 255
    t = np.clip(P, 0, 1)[..., None]; rgb = rgb * (1 - t) + 255 * t; A = np.maximum(A, P)
    R = np.dstack([rgb, A * 255]); out = Image.fromarray(np.clip(R, 0, 255).astype(np.uint8), 'RGBA'); out.save(K.OUT + n + '.png')
    print(n, L, [round(w, 2) for w, _ in prof[:12]])
    def f(x):
        b = Image.new('RGBA', x.size, (40, 40, 40, 255)); b.alpha_composite(x); return b.resize((192, 192), Image.NEAREST)
    rows.append([f(q), f(out)])
folha.folha(rows, (RAIZ + r'/imagens/zoom/opp_pt.png'), esc=1)
