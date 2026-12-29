# limpa o texto de cima da engrenagem (marca d'água) usando a simetria de rotação dela
import numpy as np, cv2
def acha(O, box, mask):
    """procura centro e ordem de simetria que melhor explicam os pixels sem texto"""
    L = O[..., 0].astype(np.float32); ok = ~mask
    y0, y1, x0, x1 = box; best = None
    for cy in np.arange((y0 + y1) / 2 - 3, (y0 + y1) / 2 + 3.5, 0.5):
        for cx in np.arange((x0 + x1) / 2 - 3, (x0 + x1) / 2 + 3.5, 0.5):
            for n in range(8, 41):
                M = cv2.getRotationMatrix2D((cx, cy), 360 / n, 1)
                R = cv2.warpAffine(L, M, (L.shape[1], L.shape[0]), flags=cv2.INTER_LINEAR, borderValue=255)
                Mk = cv2.warpAffine(ok.astype(np.uint8), M, (L.shape[1], L.shape[0]), flags=cv2.INTER_NEAREST) > 0
                sel = ok & Mk; sel[:y0] = sel[y1:] = False; sel[:, :x0] = sel[:, x1:] = False
                e = np.abs(R - L)[sel].mean()
                if best is None or e < best[0]: best = (e, cx, cy, n)
    return best
def limpa(O, mask, cx, cy, n):
    H, W = O.shape[:2]; acc = []; oks = []
    for k in range(1, n):
        M = cv2.getRotationMatrix2D((cx, cy), 360 * k / n, 1)
        acc.append(cv2.warpAffine(O, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(255, 255, 255, 255)))
        oks.append(cv2.warpAffine((~mask).astype(np.uint8), M, (W, H), flags=cv2.INTER_NEAREST) > 0)
    A = np.stack(acc).astype(np.float32); K = np.stack(oks)
    A[~K] = np.nan
    med = np.nanmedian(A, 0)
    T = O.astype(np.float32).copy(); m = mask & ~np.isnan(med[..., 0])
    T[m] = med[m]
    return T, mask & ~m   # devolve também o que ficou sem cobertura (centro)
