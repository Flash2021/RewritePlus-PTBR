# -*- coding: utf-8 -*-
"""Limpeza do ys00_en: tira a linha de tradução inglesa do karaokê e as frases vermelhas.

1) onde só o inglês tem texto: usa o quadro japonês (mesmo vídeo, mesmo quadro);
2) onde os dois têm texto: procura o fundo em quadros vizinhos, por blocos, aceitando
   deslocamento (o fundo anda/aproxima); só aceita se o entorno conhecido bater;
3) o que sobrar: reconstrói pelas bordas (inpaint)."""
import numpy as np, cv2
from scipy import ndimage as nd

BANDA_TRAD = (612, 702)   # linha da tradução inglesa (sai)
BANDA_ROM = (526, 606)    # linha do romaji (fica)
BANDA_KJP = (522, 690)    # karaokê japonês
ST = nd.generate_binary_structure(2, 2)

def rgb(y):
    Y = y[0].astype(np.float32); U = y[1].astype(np.float32) - 128; V = y[2].astype(np.float32) - 128
    return np.stack([Y + 1.402 * V, Y - 0.344 * U - 0.714 * V, Y + 1.772 * U], -1)

def _cores(c):
    R, G, B = c[..., 0], c[..., 1], c[..., 2]
    ver = (R > 110) & (R - G > 70) & (R - B > 70)
    mn = np.minimum(np.minimum(R, G), B); mx = np.maximum(np.maximum(R, G), B)
    bra = (mn > 150) & (mx - mn < 30)
    cia = (G > 140) & (B > 120) & (R < 140) & (G - R > 50)
    return ver, bra, cia

def _banda(shape, b):
    m = np.zeros(shape, bool); m[b[0]:b[1]] = True; return m

def mascaras(e, j):
    """-> (mE, mJ, rom): texto inglês a tirar, texto japonês, romaji inglês (fica)"""
    ce, cj = rgb(e), rgb(j)
    dd = np.abs(e.astype(np.int16) - j.astype(np.int16)).max(0)
    D = dd > 22
    Dl = dd > 7
    vE, bE, cE = _cores(ce); vJ, bJ, cJ = _cores(cj)
    bt = _banda(D.shape, BANDA_TRAD); bk = _banda(D.shape, BANDA_KJP); br = _banda(D.shape, BANDA_ROM)
    rom = nd.binary_dilation((bE | cE) & br & (Dl | cJ), ST, iterations=4) & D
    kE = (bE | cE) & bt & (Dl | cJ)
    dkE = e[0] < 50; dkJ = j[0] < 50
    mE = nd.binary_dilation(vE, ST, iterations=13) | nd.binary_dilation(kE, ST, iterations=6)
    mE &= ~rom
    # (bE também: onde os dois têm letra branca no mesmo pixel, o japonês não pode ser copiado)
    kJ = (bJ | cJ) & bk & (Dl | cE | bE)
    mJ = (nd.binary_dilation(vJ, ST, iterations=19) & (D | dkJ)) | (nd.binary_dilation(kJ, ST, iterations=5) & (D | dkJ)) | vJ | kJ
    return mE, mJ, rom

def parcial(e, j, mE, mJ, rom):
    """fundo parcial: P (yuv) e K (pixels de fundo conhecido)"""
    P = e.copy()
    so = mE & ~mJ
    P[:, so] = j[:, so]
    U = mE & mJ
    K = ~U & ~rom
    return P, K, U

def _corr(I, T):
    return cv2.filter2D(I, cv2.CV_32F, T, anchor=(0, 0), borderType=cv2.BORDER_CONSTANT)

def _xc(a, b, S):
    return np.fft.irfft2(np.fft.rfft2(a, S) * np.conj(np.fft.rfft2(b, S)), S)

def desloc_global(Pn, Kn, Pk, Kk, f=4, maxd=None):
    """deslocamento (dy, dx) que leva o quadro n ao k (conteúdo de k em p+d = n em p),
    por correlação normalizada mascarada (Padfield) em escala 1/f; devolve (dy, dx, ncc)"""
    def red(Y, M):
        h, w = Y.shape[0] // f, Y.shape[1] // f
        Ys = Y[:h * f, :w * f].reshape(h, f, w, f).mean((1, 3))
        Ms = M[:h * f, :w * f].reshape(h, f, w, f).min((1, 3))
        return Ys.astype(np.float64), Ms.astype(np.float64)
    F, Mf = red(Pn[0].astype(np.float32), Kn)
    G, Mg = red(Pk[0].astype(np.float32), Kk)
    S = (F.shape[0] * 2, F.shape[1] * 2)
    # correlação c[d] = sum_p A[p+d] B[p]  (A = k, B = n)
    ov = _xc(Mg, Mf, S)
    s1 = _xc(G * Mg, Mf, S); s2 = _xc(Mg, F * Mf, S)
    num = _xc(G * Mg, F * Mf, S) - s1 * s2 / np.maximum(ov, 1)
    vg = _xc(G * G * Mg, Mf, S) - s1 * s1 / np.maximum(ov, 1)
    vf = _xc(Mg, F * F * Mf, S) - s2 * s2 / np.maximum(ov, 1)
    den = np.sqrt(np.maximum(vg, 0) * np.maximum(vf, 0))
    ncc = np.where((ov > 0.3 * Mf.sum()) & (den > 1e-3 * ov * 50), num / np.maximum(den, 1e-9), -1)
    iy, ix = np.unravel_index(np.argmax(ncc), ncc.shape)
    dy = iy if iy < S[0] // 2 else iy - S[0]
    dx = ix if ix < S[1] // 2 else ix - S[1]
    return dy * f, dx * f, float(ncc[iy, ix])

def busca(Pn, Kn, Un, viz, R=8, B=32, M=16, lim=7.0):
    """preenche Un (bool) com blocos de quadros vizinhos viz=[(P, K, (dy, dx))...]
    (dy, dx = deslocamento previsto); devolve (P, falta)"""
    out = Pn.copy()
    falta = Un.copy()
    H, W = Un.shape
    ys, xs = np.where(Un)
    if not len(ys):
        return out, falta
    Yn = Pn[0].astype(np.float32)
    for by in range(ys.min() // B * B, ys.max() + 1, B):
        for bx in range(xs.min() // B * B, xs.max() + 1, B):
            u = falta[by:by + B, bx:bx + B]
            if not u.any():
                continue
            y0, y1 = max(0, by - M), min(H, by + B + M); x0, x1 = max(0, bx - M), min(W, bx + B + M)
            t = Yn[y0:y1, x0:x1]; mt = (Kn[y0:y1, x0:x1] & ~falta[y0:y1, x0:x1]).astype(np.float32)
            if mt.sum() < 0.25 * mt.size:
                continue
            th, tw = t.shape
            for Pk, Kk, (gy, gx) in viz:
                sy0, sy1 = max(0, y0 + gy - R), min(H, y1 + gy + R); sx0, sx1 = max(0, x0 + gx - R), min(W, x1 + gx + R)
                if sy1 - sy0 < th or sx1 - sx0 < tw:
                    continue
                I = Pk[0, sy0:sy1, sx0:sx1].astype(np.float32); mi = Kk[sy0:sy1, sx0:sx1].astype(np.float32)
                # SSD mascarado em todas as posições
                a = _corr(mi * I * I, mt); b = _corr(mi * I, mt * t); c = _corr(mi, mt * t * t); n = _corr(mi, mt)
                ssd = a - 2 * b + c
                hh, ww = I.shape[0] - th + 1, I.shape[1] - tw + 1
                if hh <= 0 or ww <= 0:
                    continue
                ssd = ssd[:hh, :ww]; n = n[:hh, :ww]
                ok = n > 0.6 * mt.sum()
                if not ok.any():
                    continue
                er = np.where(ok, ssd / np.maximum(n, 1), 1e9)
                iy, ix = np.unravel_index(np.argmin(er), er.shape)
                if er[iy, ix] > lim * lim:
                    continue
                oy, ox = sy0 + iy, sx0 + ix   # canto do molde no quadro k
                dy, dx = oy - y0, ox - x0
                # copia os pixels que faltam deste bloco, se conhecidos em k
                yy, xx = np.where(falta[by:by + B, bx:bx + B])
                yy = yy + by; xx = xx + bx
                ky, kx = yy + dy, xx + dx
                dentro = (ky >= 0) & (ky < H) & (kx >= 0) & (kx < W)
                yy, xx, ky, kx = yy[dentro], xx[dentro], ky[dentro], kx[dentro]
                kn = Kk[ky, kx]
                if kn.any():
                    out[:, yy[kn], xx[kn]] = Pk[:, ky[kn], kx[kn]]
                    falta[yy[kn], xx[kn]] = False
                if not falta[by:by + B, bx:bx + B].any():
                    break
    return out, falta

import os
METODO = os.environ.get('YS_RECON', 'lama')
MODELO_LAMA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'modelos_lama', 'lama_fp32.onnx')
_SESS = None

def _yuv(rgbf):
    R, G, B = rgbf[..., 0], rgbf[..., 1], rgbf[..., 2]
    Y = 0.299 * R + 0.587 * G + 0.114 * B
    return np.stack([Y, (B - Y) / 1.772 + 128, (R - Y) / 1.402 + 128], 0)

def _lama(rgb512, m512):
    global _SESS
    if _SESS is None:
        import onnxruntime as ort
        so = ort.SessionOptions(); so.intra_op_num_threads = int(os.environ.get('YS_LAMA_THREADS', '4'))
        _SESS = ort.InferenceSession(MODELO_LAMA, so, providers=['CPUExecutionProvider'])
    im = (rgb512.transpose(2, 0, 1)[None] / 255.0).astype(np.float32)
    mk = (m512[None, None] > 0.5).astype(np.float32)
    out = _SESS.run(None, {'image': im, 'mask': mk})[0][0].transpose(1, 2, 0)
    if out.max() <= 1.5:
        out = out * 255
    return np.clip(out, 0, 255)

def reconstroi_lama(P, falta):
    """LaMa (modelo de preenchimento) em janelas de 512 em volta de cada grupo de buracos"""
    F2 = nd.binary_dilation(falta, iterations=2)
    Hh, Ww = F2.shape
    rgbP = np.clip(rgb(P), 0, 255).astype(np.float32)
    out = rgbP.copy()
    mexeu = np.zeros(F2.shape, bool)
    grupos = nd.binary_dilation(F2, iterations=24)
    lab, n = nd.label(grupos)
    for sl in nd.find_objects(lab):
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        lado = int(min(max(512, (y1 - y0) + 96, (x1 - x0) + 96), Hh))
        if (x1 - x0) + 96 > lado:     # muito largo: faz em pedaços na horizontal
            lado = Hh
        cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
        xs = list(range(x0, x1, lado - 96)) if (x1 - x0) + 96 > lado else [None]
        for xa in xs:
            ccx = cx if xa is None else min(xa + lado // 2, Ww - lado // 2)
            ya = int(np.clip(cy - lado // 2, 0, Hh - lado)); xb = int(np.clip(ccx - lado // 2, 0, Ww - lado))
            crop = out[ya:ya + lado, xb:xb + lado]
            mc = F2[ya:ya + lado, xb:xb + lado].astype(np.float32)
            if mc.sum() == 0:
                continue
            c5 = cv2.resize(crop, (512, 512), interpolation=cv2.INTER_AREA) if lado != 512 else crop
            m5 = cv2.resize(mc, (512, 512), interpolation=cv2.INTER_LINEAR) if lado != 512 else mc
            r = _lama(c5, m5)
            if lado != 512:
                r = cv2.resize(r, (lado, lado), interpolation=cv2.INTER_CUBIC)
            a = cv2.GaussianBlur(mc, (0, 0), 1.0); a = np.maximum(a, mc)[..., None]
            out[ya:ya + lado, xb:xb + lado] = crop * (1 - a) + r * a
            mexeu[ya:ya + lado, xb:xb + lado] |= a[..., 0] > 0.002
    res = P.copy()
    novo = np.clip(_yuv(out) + 0.5, 0, 255).astype(np.uint8)
    res[:, mexeu] = novo[:, mexeu]      # fora dos buracos, o quadro fica byte a byte igual
    return res

def reconstroi(P, falta):
    if not falta.any():
        return P
    if METODO == 'lama':
        return reconstroi_lama(P, falta)
    F2 = nd.binary_dilation(falta, iterations=1)
    im = np.ascontiguousarray(P.transpose(1, 2, 0))
    rep = cv2.inpaint(im, F2.astype(np.uint8) * 255, 4, cv2.INPAINT_TELEA)
    return np.ascontiguousarray(rep.transpose(2, 0, 1))
