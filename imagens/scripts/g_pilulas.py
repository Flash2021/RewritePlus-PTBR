import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Botões pílula (mn_*_pbtn*): fundo limpo esticando uma coluna do botão; texto + brilho medidos por estado
import sys, os, itertools
sys.path.insert(0, (RAIZ + r'/ferramentas')); sys.path.insert(0, (RAIZ + r'/imagens'))
import g00, numpy as np, texto, folha, textos_img as T
from PIL import Image
G = (RAIZ + '/backup/g00'); OUT = (RAIZ + r'/imagens/pt/')
def quadros(n): return g00.quadros(os.path.join(G, n + '.g00'))
def molde(q, col, W=None):
    a = np.asarray(q.convert('RGBA')).astype(np.float32); w = a.shape[1]; W = W or w
    b = np.zeros((a.shape[0], W, 4), np.float32)
    b[:, :13] = a[:, :13]; b[:, W - 13:] = a[:, w - 13:]; b[:, 13:W - 13] = a[:, col:col + 1]
    return b
def compoe(Tm, M, cf, cg, g, sg):
    o = Tm.copy()
    if sg > 0:
        B = texto.borra(M, g)[..., None] * sg; B = np.clip(B, 0, 1)
        o[..., :3] = o[..., :3] * (1 - B) + cg * B
    Mm = M[..., None]
    o[..., :3] = o[..., :3] * (1 - Mm) + cf * Mm
    return o
def mascara_no(q, txt, p, sx, dx, dy):
    M, _ = texto.mascara(txt, p[0], p[1], sx, p[2]); H, W = q.size[1], q.size[0]
    z = np.zeros((H, W), np.float32); h, w = M.shape
    for yy in range(h):
        Y = yy + dy
        if 0 <= Y < H:
            x0 = max(0, dx); x1 = min(W, dx + w)
            if x1 > x0: z[Y, x0:x1] = np.maximum(z[Y, x0:x1], M[yy, x0 - dx:x1 - dx])
    return z
def centro(q, txt, p, sx, ref):
    M, _ = texto.mascara(txt, p[0], p[1], sx, p[2]); ys, xs = np.where(M > 0.4)
    # alinha o centro horizontal da caixa e a linha de base do inglês (ref = (cx, base))
    rows = (M > 0.4).sum(1); base = max(i for i, v in enumerate(rows) if v >= rows.max() * 0.3) + 1
    return int(round(ref[0] - (xs.min() + xs.max() + 1) / 2)), ref[1] - base
def ajusta(q, Tm, en, fontes, geo=None):
    O = np.asarray(q.convert('RGBA')).astype(np.float32)
    D = np.abs(O[..., :3] - Tm[..., :3]).max(-1); D[:, :14] = 0; D[:, -14:] = 0; D[:4] = 0; D[-4:] = 0
    melhor = None
    combos = [geo] if geo else itertools.product(fontes, range(14, 20), (0.84, 0.88, 0.92, 0.96, 1.0), (-0.3, 0))
    for fn, tam, sx, trk in combos:
        M0, _ = texto.mascara(en, fn, tam, sx, trk); ys, xs = np.where(M0 > 0.4)
        if not len(xs): continue
        # posição: centro do miolo claro do original
        core = D > D.max() * 0.6; cy, cx = np.where(core)
        if not len(cx): return None
        rows = (M0 > 0.4).sum(1); b0 = max(i for i, v in enumerate(rows) if v >= rows.max() * 0.3) + 1
        crow = core.sum(1); bo = max(i for i, v in enumerate(crow) if v >= crow.max() * 0.3) + 1
        ref = ((cx.min() + cx.max() + 1) / 2, bo)
        for ddx, ddy in itertools.product((-1, 0, 1), (-1, 0, 1)):
            dx, dy = centro(q, en, (fn, tam, trk), sx, ref); dx += ddx; dy += ddy
            M = mascara_no(q, en, (fn, tam, trk), sx, dx, dy)
            sel = M > 0.85
            if sel.sum() < 5: continue
            cf = np.percentile(O[sel][:, :3], 70, 0)
            ring = (texto.borra(M, 2) > 0.05) & (M < 0.05)
            for g, sg in itertools.product((0, 2, 3, 4, 5) if geo else (0,), (0.8, 1.6, 2.2, 3.0, 4.0)):
                if g == 0 and sg != 0.8: continue
                cg = np.percentile(O[ring][:, :3], 97, 0) if (g and ring.sum() > 5) else cf
                R = compoe(Tm, M, cf, cg, g or 1, sg if g else 0)
                e = float(np.abs(R[..., :3] - O[..., :3]).mean())
                if melhor is None or e < melhor[0]: melhor = (e, fn, tam, sx, trk, ref, (ddx, ddy), cf, cg, g, sg if g else 0)
    return melhor
def faz(n, en, pt, moldes, rows, grupo, fontes=('ss3sb', 'ss3b', 'segoesb', 'segoeb')):
    Q = quadros(n); feitos = {}
    iref = 2 if grupo == 'A' else 0
    q = Q[iref][1]; mr = ajusta(q, moldes[(grupo, iref)](q.width), en, fontes)
    geo = mr[1:5]
    for i, (reg, q) in enumerate(Q):
        k = (reg[0], reg[1])
        if k in feitos: feitos[k].save(OUT + '%s__%d.png' % (n, i)); continue
        Tm = moldes[(grupo, i if i < 3 else 0)](q.width)
        m = ajusta(q, Tm, en, fontes, geo)
        e, fn, tam, sx, trk, ref, dd, cf, cg, g, sg = m
        s2 = sx
        while True:
            M0, _ = texto.mascara(pt, fn, tam, s2, trk); xs = np.where((M0 > 0.4).any(0))[0]
            if xs.max() - xs.min() + 1 <= q.width - 30 or s2 < 0.7: break
            s2 -= 0.02
        dx, dy = centro(q, pt, (fn, tam, trk), s2, ref); M = mascara_no(q, pt, (fn, tam, trk), s2, dx + dd[0], dy + dd[1])
        img = Image.fromarray(np.clip(compoe(Tm, M, cf, cg, g or 1, sg), 0, 255).astype(np.uint8), 'RGBA')
        dx, dy = centro(q, en, (fn, tam, trk), sx, ref); Me = mascara_no(q, en, (fn, tam, trk), sx, dx + dd[0], dy + dd[1])
        ie = Image.fromarray(np.clip(compoe(Tm, Me, cf, cg, g or 1, sg), 0, 255).astype(np.uint8), 'RGBA')
        img.save(OUT + '%s__%d.png' % (n, i)); feitos[k] = img
        rows.append([q, ie, img]); print(n, i, fn, tam, sx, round(s2, 2), g, sg, round(e, 1))
if __name__ == '__main__':
    moldes = {}
    for gr, base, col in (('A', 'mn_cfb_asave_pbtn00', 30), ('B', 'mn_cfd_cv_pbtn00', 25)):
        for i, (reg, q) in enumerate(quadros(base)[:3]): moldes[(gr, i)] = (lambda q, col: lambda W: molde(q, col, W))(q, col)
    B = {'mn_cfb_etc_pbtn00', 'mn_cfb_scrn_pbtn02', 'mn_cfc_mspd_pbtn00', 'mn_cfd_cv_pbtn00', 'mn_cfd_cv_pbtn01', 'mn_cfe_com_pbtn00'}
    rows = []
    so = sys.argv[1:] or [k for k in T.BOTOES]
    for n in so:
        en, pt = T.BOTOES[n]
        if en == pt: continue
        faz(n, en, pt, moldes, rows, 'B' if n in B else 'A')
    for i in range(0, len(rows), 24):
        folha.folha(rows[i:i + 24], (RAIZ + r'/imagens/zoom/pilula_%d.png') % (i // 24), esc=2)
