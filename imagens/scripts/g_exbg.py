import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Fundo da galeria (mn_ex_bg00, 3 tons): só a dica do canto (o título "Gallery" já é inglês no original japonês: fica).
# "※フリック操作・ホイール操作 … ページを移動します" -> "※Arraste ou use a roda do mouse - Muda de página"
import numpy as np, caixa as K, folha, texto
from scipy import ndimage
from PIL import Image
EN = '※Flick or scroll up/down - Change page'; PT = '※Arraste ou use a roda do mouse - Muda de página'
X0, X1, Y0, Y1 = 880, 1240, 688, 718
def pinta(O, M, it=300):
    A = O.copy(); A[M] = 0; W = (~M).astype(np.float32)
    acc = A * W[..., None]
    for _ in range(it):
        s = np.zeros_like(acc); w = np.zeros_like(W)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            s += np.roll(np.roll(acc, dy, 0), dx, 1); w += np.roll(np.roll(W, dy, 0), dx, 1)
        nv = s / np.maximum(w, 1e-6)[..., None]
        acc = np.where(M[..., None] & (w[..., None] > 0), nv * np.minimum(w, 1)[..., None], acc); W = np.where(M, np.minimum(w, 1), W)
    return np.where(M[..., None], acc / np.maximum(W, 1e-6)[..., None], O)
rows = []
for i, (r, q) in enumerate(K.quadros('mn_ex_bg00')):
    O = np.asarray(q.convert('RGBA')).astype(np.float32); b = O[Y0:Y1, X0:X1].copy()
    L = b[..., :3].min(-1); bl = texto.borra(L, 3)
    txt = (L > 170) & (L > bl + 25)
    # só as manchas que começam abaixo da linha 10 da caixa: o claro da árvore no alto da caixa não é texto
    lab, nl = ndimage.label(txt); sl = ndimage.find_objects(lab)
    txt = np.isin(lab, [k + 1 for k, f in enumerate(sl) if f is not None and f[0].start >= 10 and f[0].stop > 13])
    M = texto.dilata(txt.astype(np.float32), 2) > 0.2
    Tm = pinta(b, M); Tm[..., 3] = 255
    qb = q.crop((X0, Y0, X1, Y1))
    aj = K.ajusta(qb, Tm, EN, 'dir', fontes=('ss3', 'segoe', 'ss3sb'), tams=range(11, 18), sxs=(0.85, 0.9, 0.95, 1.0, 1.05))
    s2 = aj['geo'][2]
    while True:
        Mm, dx, dy = K.posiciona(PT, aj['geo'][:2] + (s2,) + aj['geo'][3:], aj['ref'], 'dir'); xs = np.where((Mm > 0.3).any(0))[0]
        if dx + aj['dd'][0] + xs.min() >= 4 or s2 < 0.7: break
        s2 -= 0.02
    aj2 = dict(aj); aj2['geo'] = aj['geo'][:2] + (s2,) + aj['geo'][3:]
    im, _ = K.desenha(qb, Tm, PT, aj2)
    R = O.copy(); R[Y0:Y1, X0:X1] = np.asarray(im.convert('RGBA')).astype(np.float32)
    out = K.img(R); out.save(K.OUT + 'mn_ex_bg00__%d.png' % i)
    print(i, aj['geo'], round(s2, 2), aj['r'], aj['g'], aj['k'], round(aj['err'], 1))
    z = lambda x: x.resize((x.width * 2, x.height * 2), Image.NEAREST)
    rows.append([z(qb), z(K.img(Tm)), z(K.img(aj['en'])), z(im)])
folha.folha(rows, (RAIZ + r'/imagens/zoom/exbg_pt.png'), esc=1)
