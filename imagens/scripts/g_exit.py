import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Botão do minigame (ef_ys_zbtn_exit_pbtn00): "I'm done" (気が済んだ) -> "Já deu!"
# letra + contorno branco grosso + borda fina colorida; geometria pelo casamento só do miolo
import numpy as np, caixa as K, folha, texto, itertools, cv2
def dilc(Z, r):   # dilatação redonda (a do texto.dilata é quadrada e deixa o contorno grosso com cantos retos)
    if r <= 0: return Z
    k = int(np.ceil(r)); E = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))
    b = cv2.dilate(Z.astype(np.float32), E)
    return b if r == k else Z + (b - Z) * (r / k)
n = 'ef_ys_zbtn_exit_pbtn00'; Q = K.quadros(n); EN, PT = 'I’m\ndone', 'Já\ndeu!'
MIOLO = {0: lambda O: (O[..., 0] > 180) & (O[..., 1] < 60) & (O[..., 3] > 200),
         5: lambda O: (O[..., 1] > 110) & (O[..., 0] < 90) & (O[..., 3] > 200),
         6: lambda O: (O[..., 1] > 100) & (O[..., 1] < 140) & (O[..., 2] < 120) & (O[..., 3] > 200)}
def camadas(Tm, Z, cf, cw, co, r1, r2, g):
    R = Tm.copy()
    for col, rr, gg in ((co, r2, g), (cw, r1, 0)):
        A = np.clip(texto.borra(dilc(Z, rr), gg) if gg else dilc(Z, rr), 0, 1)[..., None]
        R[..., :3] = R[..., :3] * (1 - A) + col * A; R[..., 3:] = R[..., 3:] * (1 - A) + 255 * A
    Zm = Z[..., None]; R[..., :3] = R[..., :3] * (1 - Zm) + cf * Zm; R[..., 3:] = R[..., 3:] * (1 - Zm) + 255 * Zm
    return R
def mascara(txt, geo, H, W, cx, base1, pit):
    M, dx, dy = K.posiciona(txt, geo, (cx, base1), 'centro', pit); return K.no_quadro(M, H, W, dx, dy)
rows = []
for i, (r, q) in enumerate(Q):
    O = np.asarray(q.convert('RGBA')).astype(np.float32); H, W = O.shape[:2]
    if i in (1, 2): q.save(K.OUT + '%s__%d.png' % (n, i)); continue
    if i in (3, 4): continue
    if i == 0:
        Tm = O.copy(); yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot(xx - 79.5, yy - 68.5); Tm[d < 44.5] = (255, 206, 93, 255)
        # anel laranja: o contorno do "done" passa do miolo; cada pixel do anel que foge da mediana do seu raio vira essa mediana
        rb = np.round(d * 2) / 2; anel = (d >= 44.5) & (d < 58) & (O[..., 3] == 255)   # longe da borda de fora (antisserrilhado intacto)
        for rv in np.unique(rb[anel]):
            sel = anel & (rb == rv); med = np.median(O[sel], 0)
            fora = sel & (np.abs(O[..., :3] - med[:3]).max(-1) > 20); Tm[fora] = med
    else: Tm = np.zeros_like(O)
    core = MIOLO[i](O); ys, xs = np.where(core)
    cx = (xs.min() + xs.max() + 1) / 2
    best = None
    for fn, tam, sx, pit, base1 in itertools.product(('ss3b', 'segoeb'), range(26, 62, 2), (0.65, 0.7, 0.75, 0.8, 0.85, 0.9),
                                                     (40, 43, 46, 50, 53, 56, 59), range(ys.min() + 15, ys.min() + 50, 3)):
        Z = mascara(EN, (fn, tam, sx, -0.5), H, W, cx, base1, pit) > 0.5
        iou = (Z & core).sum() / max(1, (Z | core).sum())
        if best is None or iou > best[0]: best = (iou, fn, tam, sx, pit, base1)
    iou, fn, tam, sx, pit, base1 = best
    # refino fino da linha de base e do centro
    for db, dc in itertools.product(range(-2, 3), (-1.5, -1, -0.5, 0, 0.5, 1, 1.5)):
        Z = mascara(EN, (fn, tam, sx, -0.5), H, W, cx + dc, base1 + db, pit) > 0.5
        v = (Z & core).sum() / max(1, (Z | core).sum())
        if v > iou: iou, bb, cc = v, base1 + db, cx + dc
    try: base1, cx = bb, cc; del bb, cc
    except NameError: pass
    geo = (fn, tam, sx, -0.5)
    Z = mascara(EN, geo, H, W, cx, base1, pit)
    cf = np.median(O[..., :3][core & (Z > 0.9)], 0)
    anel = (texto.dilata(Z, 2) > 0.5) & (Z < 0.05); cw = np.percentile(O[..., :3][anel], 90, 0)
    anel2 = (texto.dilata(Z, 7) > 0.5) & (texto.dilata(Z, 4) < 0.5) & (O[..., 3] > 100); co = np.median(O[..., :3][anel2], 0) if anel2.sum() > 10 else cf
    eb = None
    for r1, r2, g in itertools.product((2, 3, 4, 5), (4, 5, 6, 7, 8), (0, 0.8, 1.5)):
        if r2 <= r1: continue
        e = K.erro(camadas(Tm, Z, cf, cw, co, r1, r2, g), O)
        if eb is None or e < eb[0]: eb = (e, r1, r2, g)
    e, r1, r2, g = eb
    s2 = sx
    while True:
        Z2 = mascara(PT, (fn, tam, s2, -0.5), H, W, cx, base1, pit); xs2 = np.where((texto.dilata(Z2, r2) > 0.3).any(0))[0]
        if (xs2.min() >= 2 and xs2.max() <= W - 3) or s2 < 0.6: break
        s2 -= 0.02
    im = K.img(camadas(Tm, Z2, cf, cw, co, r1, r2, g)); im.save(K.OUT + '%s__%d.png' % (n, i))
    if i == 0:
        for j in (3, 4): im.save(K.OUT + '%s__%d.png' % (n, j))
    rows.append([q, K.img(camadas(Tm, Z, cf, cw, co, r1, r2, g)), im])
    print(i, geo, pit, base1, round(float(iou), 3), r1, r2, g, round(e, 1), cf.round(), cw.round(), co.round(), round(s2, 2))
folha.folha(rows, (RAIZ + r'/imagens/zoom/exit_pt.png'), esc=1)
