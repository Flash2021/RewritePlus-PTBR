import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Cartões de pistas/personagens (mn_mmd_info_text_*, mn_mmb_info_text_*): fundo opaco, texto escuro em linhas pautadas
import sys, os
sys.path.insert(0, (RAIZ + r'/ferramentas'))
import g00, numpy as np, texto, linhas
from PIL import Image
G = (RAIZ + '/backup/g00')
PILL = (64, 46)
def carrega(n):
    return g00.quadros(os.path.join(G, n + '.g00'))[0][1].convert('RGBA')
def mascara_texto(a, lim=120):
    m = (a[..., :3].max(-1) < lim)
    m[:, :14] = False; m[:, 495:] = False; m[:PILL[1], :PILL[0]] = False
    return m
def limpa(q):
    a = np.asarray(q).astype(np.int16).copy()
    m = (a[..., :3].astype(int).sum(-1) < 520)   # tudo que é mais escuro que o fundo (~518 = 203+167+148)
    m[:, :12] = False; m[:, 496:] = False; m[:PILL[1], :PILL[0] + 2] = False
    # dilata 1 px
    d = m.copy(); d[1:] |= m[:-1]; d[:-1] |= m[1:]; d[:, 1:] |= m[:, :-1]; d[:, :-1] |= m[:, 1:]
    d[:, :12] = False; d[:, 496:] = False; d[:PILL[1], :PILL[0] + 2] = False
    d[:14] = False; d[-14:] = False
    for y in range(a.shape[0]):
        xs = np.where(d[y])[0]
        if not len(xs): continue
        seg = a[y, 14:494]; seg = seg[seg[:, :3].sum(-1) >= 500] if (seg[:, :3].sum(-1) >= 500).sum() > 20 else seg
        cor, cnt = np.unique(seg.reshape(-1, 4), axis=0, return_counts=True)
        moda = cor[cnt.argmax()]
        # vizinho limpo mais próximo na mesma linha (preserva fim das pautas): usa a moda
        a[y, xs] = moda
    return Image.fromarray(a.astype(np.uint8), 'RGBA')
def bandas(q):
    a = np.asarray(q).astype(int)
    m = mascara_texto(a)
    out = []
    for y0, y1 in linhas.faixas(m, minimo=3, junta=1):
        xs = np.where(m[y0:y1].any(0))[0]
        rows = m[y0:y1].sum(1)
        base = y0 + max(i for i, v in enumerate(rows) if v >= rows.max() * 0.3) + 1
        out.append((y0, y1, xs.min(), xs.max() + 1, base))
    return out
if __name__ == '__main__':
    for k in list(range(10, 320, 10)):
        n = 'mn_mmd_info_text_q%04d' % k; q = carrega(n)
        print(n, q.size, [(b[0], b[1], b[2], b[3]) for b in bandas(q)])
        limpa(q).save((RAIZ + r'/imagens/cartoes/') + n + '_limpo.png')
