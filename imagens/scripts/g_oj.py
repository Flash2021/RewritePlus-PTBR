# ef_ak_oj_text00 (54 quadros: a frase surge do desfoque). JP: もう、どうにかなっちゃいそうだ—— ; text01 「YES」 fica (já é YES no japonês)
import numpy as np, caixa as K, texto
from PIL import Image, ImageFilter
texto.FONTES['arial'] = 'C:/Windows/Fonts/arial.ttf'
PT = 'Acho que vou enlouquecer—'   # travessão único, padrão da tradução (o EN oficial também usa um)
Q = K.quadros('ef_ak_oj_text00'); qf = Q[53][1]; Tm = np.zeros((80, 600, 4), np.float32)
aj = K.ajusta(qf, Tm, "There's no stopping it now—", 'centro', fontes=('arial',), tams=range(18, 30), sxs=(0.95, 1.0, 1.05), tracks=(1, 1.5, 2, 2.5, 3))
print(aj['geo'], round(aj['err'], 1), aj['r'], aj['g'], aj['k'])
fin, _ = K.desenha(qf, Tm, PT, aj); en_fin = K.img(aj['en'])
def borra(im, s, a):
    x = im.filter(ImageFilter.GaussianBlur(float(s))) if s > 0.05 else im.copy()
    A = np.asarray(x).astype(np.float32); A[..., 3] *= a; return A
E = np.asarray(en_fin.convert('RGBA')).astype(np.float32); ref = np.asarray(qf.convert('RGBA')).astype(np.float32)
for i, (r, q) in enumerate(Q):
    O = np.asarray(q.convert('RGBA')).astype(np.float32)
    best = None
    for s in np.arange(0, 24.1, 0.5):
        B = borra(en_fin, s, 1.0); m = B[..., 3].max()
        if m < 1: continue
        a = min(1.0, O[..., 3].max() / m) if m > 0 else 1
        e = np.abs(B[..., 3] * a - O[..., 3]).mean()
        if best is None or e < best[0]: best = (e, s, a)
    _, s, a = best
    im = Image.fromarray(np.clip(borra(fin, s, a), 0, 255).astype(np.uint8), 'RGBA'); im.save(K.OUT + 'ef_ak_oj_text00__%d.png' % i)
    if i % 9 == 0 or i == 53: print(i, round(best[0], 2), s, round(a, 2))
