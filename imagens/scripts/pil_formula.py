# Fórmula da tela do modo automático (mn_cfc_bg02): letra escura com contorno claro grosso, sobre pílula lisa
import caixa as K, numpy as np
from PIL import Image
BX = (676, 252, 1040, 296)
def faz(O0, A, en, pt, log=print):
    x0, y0, x1, y1 = BX
    crop = Image.fromarray(O0[y0:y1, x0:x1].astype(np.uint8), 'RGBA'); Tm = A[y0:y1, x0:x1].copy()
    aj = K.ajusta(crop, Tm, en, 'centro', fontes=('ss3sb', 'ss3b', 'segoesb', 'segoeb', 'ss3', 'segoe'), tams=range(11, 18),
                  sxs=(0.8, 0.85, 0.9, 0.95, 1.0), tracks=(-1.0, -0.5, 0, 0.5), claro=False, nucleo=lambda O: O[..., :3].mean(-1) < 120,
                  zona=(8, x1 - x0 - 8, 8, y1 - y0 - 8))
    im, s2 = K.desenha(crop, Tm, pt, aj, 334)
    log('formula', aj['geo'], aj['r'], aj['g'], aj['k'], round(aj['err'], 1), round(s2, 2), aj['cf'], aj['ch'])
    A[y0:y1, x0:x1] = np.asarray(im).astype(np.float32)
    return crop, K.img(aj['en']), im
