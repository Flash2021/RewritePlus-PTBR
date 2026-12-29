import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Motor genérico: texto sobre caixa/pílula (opaca ou semitransparente).
# Fundo: estica uma coluna limpa sobre a faixa do texto. Texto: preenchimento + halo (contorno/brilho) medidos no inglês.
import sys, os, itertools
sys.path.insert(0, (RAIZ + r'/ferramentas')); sys.path.insert(0, (RAIZ + r'/imagens'))
import g00, numpy as np, texto
from PIL import Image
G = (RAIZ + '/backup/g00'); OUT = (RAIZ + r'/imagens/pt/')
REF_OVR = [None]
HALO_OVR = [None]  # (r, g, k) fixo quando a busca exagera o contorno
def quadros(n): return g00.quadros(os.path.join(G, n + '.g00'))
def limpa(q, x0, x1, col, y0=0, y1=None):
    a = np.asarray(q.convert('RGBA')).astype(np.float32).copy(); y1 = y1 or a.shape[0]
    if col == 'plano':   # fundo liso: pinta o retângulo com a cor mais comum dele
        seg = a[y0:y1, x0:x1].reshape(-1, 4).astype(np.int32); cor, cnt = np.unique(seg, axis=0, return_counts=True)
        a[y0:y1, x0:x1] = cor[cnt.argmax()]; return a
    a[y0:y1, x0:x1] = a[y0:y1, col:col + 1]; return a
def no_quadro(M, H, W, dx, dy):
    z = np.zeros((H, W), np.float32); h, w = M.shape
    ys0, xs0 = max(0, dy), max(0, dx); ys1, xs1 = min(H, dy + h), min(W, dx + w)
    if ys1 > ys0 and xs1 > xs0: z[ys0:ys1, xs0:xs1] = M[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    return z
def _base(m):
    rows = (m > 0.4).sum(1); return max(i for i, v in enumerate(rows) if v >= rows.max() * 0.3) + 1
def posiciona(txt, geo, ref, alinha, pitch=None):
    fn, tam, sx, trk = geo
    M, _ = texto.mascara(txt, fn, tam, sx, trk, pitch, alinha='centro' if alinha == 'centro' else alinha)
    xs = np.where((M > 0.4).any(0))[0]; first = txt.split('\n')[0]
    M1, _ = texto.mascara(first, fn, tam, sx, trk); b = _base(M1)
    if alinha == 'centro': dx = int(round(ref[0] - (xs.min() + xs.max() + 1) / 2))
    elif alinha == 'dir': dx = ref[0] - xs.max() - 1
    else: dx = ref[0] - xs.min()
    return M, dx, ref[1] - b
def compoe(Tm, M, cf, ch, r, g, k):
    R = Tm.copy()
    if k > 0:
        H = np.clip(texto.borra(texto.dilata(M, r) if r else M, g) * k, 0, 1)[..., None]
        R[..., :3] = R[..., :3] * (1 - H) + ch * H; R[..., 3:] = R[..., 3:] * (1 - H) + 255 * H
    Mm = M[..., None]; R[..., :3] = R[..., :3] * (1 - Mm) + cf * Mm; R[..., 3:] = R[..., 3:] * (1 - Mm) + 255 * Mm
    return R
def erro(R, O):
    return float(np.abs(R[..., :3] * R[..., 3:] / 255 - O[..., :3] * O[..., 3:] / 255).mean() + np.abs(R[..., 3] - O[..., 3]).mean() * 0.5)
def ajusta(q, Tm, en, alinha='centro', fontes=('ss3sb', 'segoesb', 'ss3', 'segoe', 'ss3b', 'segoeb'), tams=None, sxs=(0.85, 0.9, 0.95, 1.0, 1.05),
           tracks=(0, 0.5, 1.0), geo=None, pitch=None, claro=True, zona=None, nucleo=None, ref=None):
    O = np.asarray(q.convert('RGBA')).astype(np.float32); H, W = O.shape[:2]
    D = np.abs(O[..., :3] - Tm[..., :3]).max(-1) + np.abs(O[..., 3] - Tm[..., 3])
    lum = O[..., :3].mean(-1)
    if zona:
        D[:, :zona[0]] = 0; D[:, zona[1]:] = 0
        if len(zona) > 2: D[:zona[2]] = 0; D[zona[3]:] = 0
    core = (D > 40) & ((lum > np.percentile(lum[D > 40], 60)) if claro else (lum < np.percentile(lum[D > 40], 40)))
    if nucleo is not None: core = nucleo(O) & (D > 10)
    if core.sum() < 10: core = D > 40
    cy, cx = np.where(core)
    rows_ = core.sum(1)
    # linha de base da 1ª linha do texto
    ys = np.where(rows_ > 0)[0]; ylin = ys.min()
    seg = [y for y in ys if y < ylin + (pitch or 1000)]
    first = core[:seg[-1] + 1] if pitch else core
    bo = _base(first.astype(np.float32))
    if alinha == 'centro': ref = ((cx.min() + cx.max() + 1) / 2, bo)
    elif alinha == 'dir': ref = (cx.max() + 1, bo)
    else: ref = (cx.min(), bo)
    if REF_OVR[0] is not None: ref = REF_OVR[0]
    if ref is not None: ref = ref
    if geo is None:
        best = None; oh = None
        cm = core.astype(np.float32)
        tams = tams or range(7, 40)
        for fn, tam, sx, trk in itertools.product(fontes, tams, sxs, tracks):
            M, dx, dy = posiciona(en, (fn, tam, sx, trk), ref, alinha, pitch)
            Z = no_quadro(M, H, W, dx, dy)
            if Z.sum() < 5: continue
            v = float((texto.borra(Z, 0.8) * texto.borra(cm, 0.8)).sum() / np.sqrt((texto.borra(Z, 0.8) ** 2).sum() * (texto.borra(cm, 0.8) ** 2).sum() + 1e-6))
            if best is None or v > best[0]: best = (v, (fn, tam, sx, trk))
        geo = best[1]
    best = None
    for ddx, ddy in itertools.product((-1, 0, 1), (-1, 0, 1)):
        M, dx, dy = posiciona(en, geo, ref, alinha, pitch); Z = no_quadro(M, H, W, dx + ddx, dy + ddy)
        sel = Z > min(0.85, Z.max() * 0.8)
        if sel.sum() < 1: continue
        cf = np.percentile(O[sel][:, :3], 75 if claro else 8, 0)
        ring = (texto.dilata(Z, 2) > 0.5) & (Z < 0.05) & (D > 20)
        ch = np.median(O[ring][:, :3], 0) if ring.sum() > 5 else Tm[..., :3].mean((0, 1))
        for r, g, k in ([HALO_OVR[0]] if HALO_OVR[0] else [(0, 0, 0)] + list(itertools.product((0, 1, 1.5, 2, 3), (0.6, 1, 2, 3), (0.8, 1.5, 3, 5)))):
            R = compoe(Tm, Z, cf, ch, r, g, k); e = erro(R, O)
            if best is None or e < best[0]: best = (e, (ddx, ddy), cf, ch, r, g, k, R)
    e, dd, cf, ch, r, g, k, R = best
    return dict(geo=geo, ref=ref, dd=dd, cf=cf, ch=ch, r=r, g=g, k=k, err=e, en=R, alinha=alinha, pitch=pitch)
def desenha(q, Tm, pt, aj, larg=None):
    H, W = Tm.shape[:2]; fn, tam, sx, trk = aj['geo']; s2 = sx
    while True:
        M, dx, dy = posiciona(pt, (fn, tam, s2, trk), aj['ref'], aj['alinha'], aj['pitch'])
        xs = np.where((M > 0.4).any(0))[0]
        if larg is None or xs.max() - xs.min() + 1 <= larg or s2 < 0.65: break
        s2 -= 0.02
    Z = no_quadro(M, H, W, dx + aj['dd'][0], dy + aj['dd'][1])
    R = compoe(Tm, Z, aj['cf'], aj['ch'], aj['r'], aj['g'], aj['k'])
    return Image.fromarray(np.clip(R, 0, 255).astype(np.uint8), 'RGBA'), s2
def img(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
