# Ajuste em camadas para rótulos de interface: brilho (com teto) + contorno + preenchimento (gradiente por linha) sobre fundo limpo
import ui_base as U, texto, numpy as np, itertools
from PIL import Image
def mask_txt(txt, fn, tam, sx, trk):
    M, _ = texto.mascara(txt, fn, tam, sx, trk); return M
def base_of(m):
    rows = (m > 0.5).sum(1); idx = [i for i, v in enumerate(rows) if v >= rows.max() * 0.25]; return max(idx) + 1
def base_row(fn, tam):
    return 4 + texto.fonte(fn, tam * texto.SS).getmetrics()[0] / texto.SS
def place(M, H, W, cx, base, alinha='centro', x0=None, br=None):
    xs = np.where((M > 0.4).any(0))[0]
    if alinha == 'centro': dx = int(round(cx - (xs.min() + xs.max() + 1) / 2))
    elif alinha == 'esq': dx = int(round(x0 - xs.min()))
    else: dx = int(round(x0 - xs.max() - 1))
    dy = int(round(base - (br if br is not None else base_of(M))))
    z = np.zeros((H, W), np.float32); h, w = M.shape
    ys0, xs0 = max(0, dy), max(0, dx); ys1, xs1 = min(H, dy + h), min(W, dx + w)
    if ys1 > ys0 and xs1 > xs0: z[ys0:ys1, xs0:xs1] = M[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    return z
def dil(M, r): return texto.dilata(M, r) if r else M
def geo_fit(S, en, fontes, alinha='centro', sxs=np.arange(0.78, 1.26, 0.04), trks=(-1, -0.5, 0, 0.5, 1, 1.5, 2), ros=(0, 1, 1.5, 2, 2.5, 3), tams=None):
    H, W = S.shape; ys, xs = np.where(S)
    cx = (xs.min() + xs.max() + 1) / 2; x0 = xs.min(); x1 = xs.max() + 1
    bS = base_of(S.astype(np.float32)); hS = ys.max() - ys.min() + 1; wS = x1 - x0
    best = None
    for fn in fontes:
        for ro in ros:
            for tam in (tams or range(max(6, int(hS * 0.6)), int(hS * 1.8))):
                for trk in trks:
                    M0 = mask_txt(en, fn, tam, 1.0, trk)
                    for sx in sxs:
                        M = np.asarray(Image.fromarray((M0 * 255).astype(np.uint8)).resize((max(1, round(M0.shape[1] * sx)), M0.shape[0]), Image.LANCZOS)).astype(np.float32) / 255
                        D = dil(M, ro); ysd = np.where((D > 0.5).any(1))[0]; xsd = np.where((D > 0.5).any(0))[0]
                        if not len(ysd): continue
                        if len(tams or []) != 1 and (abs((ysd.max() - ysd.min() + 1) - hS) > 3 or abs((xsd.max() - xsd.min() + 1) - wS) > max(3, wS * 0.06)): continue
                        for db in (-3, -2, -1, 0, 1, 2, 3):
                            Z = place(D, H, W, cx if alinha == 'centro' else None, bS + db, alinha, x0 if alinha == 'esq' else x1, base_row(fn, tam))
                            Zb = Z > 0.5; iou = (Zb & S).sum() / max(1, (Zb | S).sum())
                            if best is None or iou > best[0]: best = (iou, fn, tam, sx, trk, ro, db)
    iou, fn, tam, sx, trk, ro, db = best
    return dict(iou=iou, fn=fn, tam=tam, sx=sx, trk=trk, ro=ro, base=bS + db, cx=cx, x0=x0, x1=x1, alinha=alinha)
def M_of(txt, p, sx=None):
    M0 = mask_txt(txt, p['fn'], p['tam'], 1.0, p['trk']); s = sx or p['sx']
    return np.asarray(Image.fromarray((M0 * 255).astype(np.uint8)).resize((max(1, round(M0.shape[1] * s)), M0.shape[0]), Image.LANCZOS)).astype(np.float32) / 255
def erode(Z, r): return 1 - texto.dilata(1 - Z, r)
def camadas(Tm, Z, p):
    R = Tm.copy()
    if p.get('ri'):   # traço interno: a letra toda com a cor do contorno, o miolo (erodido) com a cor de dentro
        q = dict(p); q['ri'] = 0; q['cf'] = p['co_i']; q.pop('cf_rows', None); q['fa'] = p.get('fa_i', 255)
        R = camadas(Tm, Z, q); Ze = np.clip(erode(Z, p['ri']), 0, 1)[..., None]
        cf = p['cf']; fa = p.get('fa', 255)
        if fa < 250: R[..., :3] = R[..., :3] * (1 - Ze) + cf * Ze; R[..., 3:] = R[..., 3:] * (1 - Ze) + fa * Ze
        else: R[..., :3] = R[..., :3] * (1 - Ze) + cf * Ze; R[..., 3:] = R[..., 3:] * (1 - Ze) + 255 * Ze
        return R
    if p.get('sh'):   # sombra deslocada (dx, dy, alfa, cor)
        dx, dy, sa = p['sh'][:3]; Zs = np.zeros_like(Z); H, W = Z.shape
        Zs[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = Z[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]
        A = (np.clip(dil(Zs, p.get('ro', 0)), 0, 1) * sa)[..., None]; cs = np.array(p['sh'][3] if len(p['sh']) > 3 else (0, 0, 0), np.float32)
        R[..., :3] = (R[..., :3] * R[..., 3:] / 255 * (1 - A) + cs * A) / np.maximum(1e-3, (R[..., 3:] / 255 * (1 - A) + A)); R[..., 3:] = R[..., 3:] * (1 - A) + 255 * A
    if p.get('gk', 0) > 0:
        A = np.clip(texto.borra(dil(Z, p['gr']), p['gg']) * p['gk'], 0, p['gcap'])[..., None]
        R[..., :3] = (R[..., :3] * R[..., 3:] / 255 * (1 - A) + p['cg'] * A) / np.maximum(1e-3, (R[..., 3:] / 255 * (1 - A) + A)); R[..., 3:] = R[..., 3:] * (1 - A) + 255 * A
    if p.get('hk', 0) > 0:
        A = np.clip(texto.borra(dil(Z, p['hr']), p['hg']) * p['hk'], 0, 1)[..., None]
        R[..., :3] = (R[..., :3] * R[..., 3:] / 255 * (1 - A) + p['ch'] * A) / np.maximum(1e-3, (R[..., 3:] / 255 * (1 - A) + A)); R[..., 3:] = R[..., 3:] * (1 - A) + 255 * A
    if p['ro'] > 0:
        A = np.clip(dil(Z, p['ro']), 0, 1)[..., None] * p.get('oa', 1.0)
        R[..., :3] = (R[..., :3] * R[..., 3:] / 255 * (1 - A) + p['co'] * A) / np.maximum(1e-3, (R[..., 3:] / 255 * (1 - A) + A)); R[..., 3:] = R[..., 3:] * (1 - A) + 255 * A
    A = Z[..., None]; cf = p['cf_rows'][:, None, :] if 'cf_rows' in p else p['cf']
    if p.get('fa', 255) < 250:   # preenchimento semitransparente: substitui (não compõe)
        R[..., :3] = R[..., :3] * (1 - A) + cf * A; R[..., 3:] = R[..., 3:] * (1 - A) + p['fa'] * A
    else:
        R[..., :3] = (R[..., :3] * R[..., 3:] / 255 * (1 - A) + cf * A) / np.maximum(1e-3, (R[..., 3:] / 255 * (1 - A) + A)); R[..., 3:] = R[..., 3:] * (1 - A) + 255 * A
    if p.get('anel'):   # linha escura logo dentro da borda da letra (letra vazada)
        import cv2
        if p.get('anel_dil'):
            Zd = np.clip(dil(Z, p['anel_dil']), 0, 1); A = Zd[..., None]
            R[..., :3] = R[..., :3] * (1 - A) + p['cf'] * A; R[..., 3:] = R[..., 3:] * (1 - A) + 255 * A; Z = Zd
        k = int(p['anel']); Zi = cv2.erode(Z.astype(np.float32), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1)))
        A = np.clip(Z - Zi, 0, 1)[..., None]
        R[..., :3] = R[..., :3] * (1 - A) + np.array(p['anel_c'], np.float32) * A
    if p.get('inl'):   # fio interno: miolo erodido com outra cor
        A = np.clip(erode(Z, p['inl']), 0, 1)[..., None] * p.get('inl_a', 1.0)
        R[..., :3] = R[..., :3] * (1 - A) + np.array(p['inl_c'], np.float32) * A
    return R
def erro(R, O): return float(np.abs(R[..., :3] * R[..., 3:] / 255 - O[..., :3] * O[..., 3:] / 255).mean() + np.abs(R[..., 3] - O[..., 3]).mean() * 0.5)
def cores(O, Tm, en, p, grad=True):
    H, W = O.shape[:2]; Z = place(M_of(en, p), H, W, p['cx'], p['base'], p['alinha'], p['x0'] if p['alinha'] == 'esq' else p['x1'], base_row(p['fn'], p['tam']))
    p['Z_en'] = Z
    core = texto.dilata(Z, 0) > 0.95
    er = Z > 0.98
    p['cf'] = np.median(O[..., :3][er], 0) if er.sum() > 3 else np.median(O[..., :3][Z > 0.8], 0)
    p['fa'] = float(np.median(O[..., 3][er])) if er.sum() > 3 else 255.0
    if p.get('cf_pct'):
        sel = Z > 0.75
        if sel.sum() > 3: p['cf'] = np.percentile(O[..., :3][sel], p['cf_pct'], 0); p['fa'] = float(np.percentile(O[..., 3][sel], p['cf_pct']))
    if grad:
        rows = np.tile(p['cf'], (H, 1)).astype(np.float32)
        for y in range(H):
            m = er[y]
            if m.sum() >= 2: rows[y] = np.median(O[y, m, :3], 0)
        # suaviza linhas sem amostra por interpolação
        ok = np.array([er[y].sum() >= 2 for y in range(H)])
        if ok.sum() >= 2:
            yy = np.where(ok)[0]
            for c in range(3): rows[:, c] = np.interp(np.arange(H), yy, rows[yy, c])
        p['cf_rows'] = rows
    if p.get('ri'):
        Ze = erode(Z, p['ri']); edge = (Z > 0.6) & (Ze < 0.3); inn = Ze > 0.9
        if inn.sum() > 3: p['cf'] = np.median(O[..., :3][inn], 0); p['fa'] = float(np.median(O[..., 3][inn]))
        p['co_i'] = np.percentile(O[..., :3][edge], p.get('co_pct', 50), 0) if edge.sum() > 3 else p['cf']
        p['fa_i'] = float(np.percentile(O[..., 3][edge], 90)) if edge.sum() > 3 else 255
    if p['ro'] > 0:
        ring = (dil(Z, p['ro']) > 0.9) & (Z < 0.05)
        p['co'] = np.median(O[..., :3][ring], 0) if ring.sum() > 3 else p['cf']
        if p.get('co_max'): p['co'] = np.percentile(O[..., :3][ring], p.get('co_pct', 85), 0) if ring.sum() > 3 else p['cf']
        if p.get('co_fix') is not None: p['co'] = np.array(p['co_fix'], np.float32)
        if p.get('cf_fix') is not None: p['cf'] = np.array(p['cf_fix'], np.float32); p['fa'] = 255.0; p.pop('cf_rows', None)
    best = None
    D = dil(Z, p['ro']) if p['ro'] else Z
    fora = D < 0.05
    gl = fora & (O[..., 3] > Tm[..., 3] + 8)
    if gl.sum() > 10 and not p.get('sem_brilho'):
        cg = np.median(O[..., :3][gl], 0); cap = float(np.percentile(O[..., 3][gl], 98) / 255)
        for gr, gg, gk in itertools.product((0, 1, 2, 3, 4), (0.8, 1.2, 1.8, 2.5, 3.5, 5), (0.8, 1.2, 1.6, 2.2, 3, 4.5, 7)):
            q = dict(p, gr=gr, gg=gg, gk=gk, gcap=cap, cg=cg)
            e = erro(camadas(Tm, Z, q), O)
            if best is None or e < best[0]: best = (e, gr, gg, gk)
        p.update(gr=best[1], gg=best[2], gk=best[3], gcap=cap, cg=cg)
        perto = fora & (dil(Z, p['ro'] + 2) > 0.5) & (O[..., 3] > 100)
        if p.get('halo2', True) and perto.sum() > 10:
            ch = np.percentile(O[..., :3][perto], 70, 0); b2 = (p['err'] if 'err' in p else 1e9, 0, 0, 0)
            b2 = (erro(camadas(Tm, Z, p), O), 0, 1, 0)
            for hr, hg, hk in itertools.product((0, 0.5, 1, 1.5, 2), (0.6, 1, 1.5, 2.2), (0.3, 0.5, 0.8, 1.2, 2)):
                e = erro(camadas(Tm, Z, dict(p, hr=hr, hg=hg, hk=hk, ch=ch)), O)
                if e < b2[0]: b2 = (e, hr, hg, hk)
            p.update(hr=b2[1], hg=b2[2], hk=b2[3], ch=ch)
    if p.get('fa_fix') is not None: p['fa'] = float(p['fa_fix'])
    p['err'] = erro(camadas(Tm, Z, p), O)
    return p
def desenha(Tm, pt, p, larg=None, sx_min=0.82):
    H, W = Tm.shape[:2]; s = p['sx']; p = dict(p); tam0 = p['tam']
    if larg is None: larg = W - 2 * p.get('margem', 2)
    while True:
        M = M_of(pt, p, s); D = dil(M, p['ro'])
        xs = np.where((D > 0.3).any(0))[0]
        if xs.max() - xs.min() + 1 <= larg: break
        if s > sx_min: s -= 0.02
        elif p['tam'] > tam0 * 0.7: p['tam'] -= 1
        else: break
    Z = place(M, H, W, p['cx'], p['base'], p['alinha'], p['x0'] if p['alinha'] == 'esq' else p['x1'], base_row(p['fn'], p['tam']))
    return camadas(Tm, Z, p), (s, p['tam'])
def img(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
