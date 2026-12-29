# -*- coding: utf-8 -*-
"""Estilo B do op00: frases verdes com palavras de tamanhos diferentes (Gabriola),
reveladas da esquerda para a direita, com zoom lento.

Para cada quadro mede na legenda inglesa: zoom/deslocamento (z, tx, ty, ajuste linear),
desfoque s e a visibilidade por coluna (revelação + opacidade). A legenda PT recebe a
mesma transformação e a visibilidade mapeada pela posição relativa na linha.
"""
import numpy as np
import cv2
from scipy import ndimage as nd
import op00_pt as O

W, H = O.W, O.H


def layout(pal, z, tx, ty, cx, cy, y0, y1, fonte, neg=0.0):
    g = np.zeros((y1 - y0, W), np.float32)
    for w, tam, x, b in pal:
        c = {'fonte': fonte, 'tam': tam * z, 'neg': neg}
        g = np.maximum(g, O.texto(w, c, cx + (x - cx) * z + tx, cy + (b - cy) * z + ty, y0, y1))
    return g


def extensao(pal, fonte, neg=0.0):
    """x inicial e final (sem transformação) da linha"""
    g = layout(pal, 1.0, 0, 0, 640, 400, 250, 560, fonte, neg)
    xs = np.where(g.max(0) > 0.05)[0]
    return float(xs.min()), float(xs.max())


def faixa_y(seg):
    bs = [p[3] for p in seg['palavras_en']] + [p[3] for p in seg['palavras_pt']]
    return max(0, int(min(bs) - seg.get('acima', 75))), min(H, int(max(bs) + seg.get('abaixo', 40)))


def params(seg, k):
    z = seg['z'][0] + seg['z'][1] * k
    tx = seg['tx'][0] + seg['tx'][1] * k
    ty = seg['ty'][0] + seg['ty'][1] * k
    return z, tx, ty


def vis_pt_colunas(seg, k, vis_en, z, tx):
    """visibilidade da linha PT em cada coluna do quadro"""
    cx = seg['cx']
    X = np.arange(W, dtype=np.float32)
    xl = (X - cx - tx) / z + cx                      # coordenada no layout
    e0, e1 = seg['ext_en']; p0, p1 = seg['ext_pt']
    xe = e0 + (xl - p0) * (e1 - e0) / (p1 - p0)       # coluna correspondente no inglês (layout)
    xe_q = cx + (xe - cx) * z + tx                    # ... e no quadro
    return np.interp(xe_q, X, vis_en, left=vis_en[0], right=vis_en[-1])


def quadro(seg, n, e, j, vis_en):
    y0, y1 = faixa_y(seg)
    k = n - seg['ini']
    if vis_en.max() < 0.02:
        return e
    z, tx, ty = params(seg, k)
    F = seg['fonte']
    E = e[:, y0:y1].astype(np.float32); J = j[:, y0:y1].astype(np.float32)
    gen = layout(seg['palavras_en'], z, tx, ty, seg['cx'], seg['cy'], y0, y1, F, seg.get('neg', 0))
    gpt = layout(seg['palavras_pt'], z, tx, ty, seg['cx'], seg['cy'], y0, y1, F, seg.get('neg', 0))
    s = seg['s'][k]
    raio = int(np.ceil(5 + 2.5 * s))
    M = nd.binary_dilation(gen > 0.01, iterations=raio)
    cl = O.limpa_af(E, J, M, 10)
    mf = np.clip(nd.gaussian_filter(nd.binary_dilation(M, iterations=2).astype(np.float32), 1.2), 0, 1)
    bg = E * (1 - mf) + cl * mf
    v = vis_pt_colunas(seg, k, vis_en, z, tx)
    gs = nd.gaussian_filter(gpt, s) if s > 0 else gpt
    a = gs * v[None, :]
    sg, kk = seg.get('brilho', [1.5, 0.0])
    if kk > 0:
        gw = np.clip(kk * nd.gaussian_filter(a, sg), 0, 1)
        bg = bg * (1 - gw) + O.BR * gw
    out = bg * (1 - a) + np.asarray(seg['cor'], np.float32)[:, None, None] * a
    f = e.copy()
    f[:, y0:y1] = np.clip(np.round(out), 0, 255).astype(np.uint8)
    return f


# ------------------------------------------------------------------ análise
def analisa(seg, es, js, log=print):
    F = seg['fonte']
    y0, y1 = faixa_y(seg)
    n = len(es)
    cx, cy = seg['cx'], seg['cy']
    seg['ext_en'] = list(extensao(seg['palavras_en'], F, seg.get('neg', 0)))
    seg['ext_pt'] = list(extensao(seg['palavras_pt'], F, seg.get('neg', 0)))
    # mapas de texto (|E - fundo|)
    Ts, cls = [], []
    for k in range(n):
        E = es[k][:, y0:y1].astype(np.float32); J = js[k][:, y0:y1].astype(np.float32)
        D = np.abs(E - J).sum(0); D = np.abs(D - nd.gaussian_filter(D, 10))
        M = nd.binary_dilation(D > 15, iterations=4)
        cl = O.limpa_af(E, J, M, 12)
        Ts.append(np.abs(E - cl).sum(0)); cls.append(cl)
    # 1) zoom e deslocamento: casamento de molde em vários quadros
    pts = []
    zs = np.arange(0.90, 1.14, 0.01)
    moldes = {}
    for z in zs:
        g = layout(seg['palavras_en'], z, 0, 0, cx, cy, y0 - 60, y1 + 60, F, seg.get('neg', 0))
        ys = np.where(g.max(1) > 0.02)[0]; xs = np.where(g.max(0) > 0.02)[0]
        moldes[round(z, 3)] = (g[ys.min():ys.max() + 1, xs.min():xs.max() + 1], xs.min(), ys.min() + y0 - 60)
    for k in range(0, n, 3):
        best = None
        for z, (tpl, gx, gy) in moldes.items():
            if tpl.shape[0] > Ts[k].shape[0] or tpl.shape[1] > W:
                continue
            r = cv2.matchTemplate(Ts[k].astype(np.float32), tpl, cv2.TM_CCOEFF_NORMED)
            _, mx, _, loc = cv2.minMaxLoc(r)
            if best is None or mx > best[0]:
                best = (mx, z, loc[0] - gx, loc[1] + y0 - gy)
        if best[0] > seg.get('limiar', 0.7):
            pts.append((k,) + best[1:])
    P = np.array(pts, float)
    A = np.vstack([np.ones(len(P)), P[:, 0]]).T
    seg['z'] = [float(x) for x in np.linalg.lstsq(A, P[:, 1], rcond=None)[0]]
    seg['tx'] = [float(x) for x in np.linalg.lstsq(A, P[:, 2], rcond=None)[0]]
    seg['ty'] = [float(x) for x in np.linalg.lstsq(A, P[:, 3], rcond=None)[0]]
    log('   zoom %.4f%+.5f*k  tx %.2f%+.3f*k  ty %.2f%+.3f*k  (%d pontos)' % (
        seg['z'][0], seg['z'][1], seg['tx'][0], seg['tx'][1], seg['ty'][0], seg['ty'][1], len(P)))
    # 2) cor: E - cl = p*C - p*cl nos núcleos (mínimos quadrados em p e p*C, vários fundos)
    Xs, Ys = [], []
    for k, *_ in pts:
        k = int(k)
        z, tx, ty = params(seg, k)
        g = layout(seg['palavras_en'], z, tx, ty, cx, cy, y0, y1, F, seg.get('neg', 0))
        core = nd.binary_erosion(g > 0.9)
        if core.sum() < 100:
            continue
        E = es[k][:, y0:y1][:, core].astype(np.float32); L = cls[k][:, core]
        for c in range(3):
            z4 = np.zeros((core.sum(), 4), np.float32); z4[:, 0] = -L[c]; z4[:, 1 + c] = 1
            Xs.append(z4); Ys.append(E[c] - L[c])
    X = np.vstack(Xs); Y = np.concatenate(Ys)
    sol = np.linalg.lstsq(X, Y, rcond=None)[0]
    p_med = float(sol[0])
    if seg.get('cor_auto', True) or 'cor' not in seg:
        seg['cor'] = [float(x) for x in np.clip(sol[1:] / max(p_med, 1e-3), 0, 255)]
        seg['cor_auto'] = True
    log('   opacidade média do núcleo %.2f' % p_med)
    C = np.array(seg['cor'], np.float32)[:, None, None]
    log('   cor', np.round(seg['cor'], 1))
    # 3) desfoque e visibilidade por coluna
    vis = np.zeros((n, W), np.float16)
    ss = []
    for k in range(n):
        z, tx, ty = params(seg, k)
        g = layout(seg['palavras_en'], z, tx, ty, cx, cy, y0, y1, F, seg.get('neg', 0))
        E = es[k][:, y0:y1].astype(np.float32); cl = cls[k]
        # alfa observado: projeção de (E-cl) em (C-cl)
        dC = C - cl
        al = ((E - cl) * dC).sum(0) / np.maximum((dC * dC).sum(0), 100.0)
        reg = nd.binary_dilation(g > 0.01, iterations=6)
        best = None
        for s in (0, 0.5, 1, 1.5, 2, 3, 4, 6):
            gs = nd.gaussian_filter(g, s) if s else g
            num = (al * gs * reg).sum(0); den = (gs * gs * reg).sum(0)
            v = np.where(den > 0.5, num / np.maximum(den, 1e-6), np.nan)
            vv = np.nan_to_num(v, nan=0.0)
            err = float(np.abs(al - gs * np.clip(vv, 0, 1)[None])[reg].mean())
            if best is None or err < best[0]:
                best = (err, s, v)
        _, s, v = best
        # preenche colunas sem glifo por interpolação e suaviza
        X = np.arange(W)
        ok = ~np.isnan(v)
        if ok.sum() < 5:
            vk = np.zeros(W)
        else:
            vk = np.interp(X, X[ok], np.clip(v[ok], 0, 1.2))
            vk = nd.uniform_filter1d(vk, 15)
        vis[k] = np.clip(vk, 0, 1)
        ss.append(float(s))
    ss = nd.median_filter(np.array(ss), 5, mode='nearest')
    seg['s'] = [float(x) for x in ss]
    log('   s:', ' '.join('%g' % x for x in ss))
    log('   vis média:', ' '.join('%.2f' % vis[k][int(seg['ext_en'][0]):int(seg['ext_en'][1])].astype(float).mean() for k in range(n)))
    return vis
