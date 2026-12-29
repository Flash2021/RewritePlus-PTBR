import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Aba Som: "Other - ♂/♀" (mn_cfd_cv_face00 quadros 12 e 13) — o JP tem その他 男/女.
# Fundo liso: apaga o texto, desenha "Outros -"/"Outras -" calibrado contra "Other -" e reaproveita o símbolo original.
import sys, os, itertools
sys.path.insert(0, (RAIZ + r'/ferramentas')); sys.path.insert(0, (RAIZ + r'/imagens'))
import g00, numpy as np, folha
from PIL import Image, ImageDraw, ImageFont, ImageFilter
G = (RAIZ + r'/backup/g00_original'); OUT = (RAIZ + r'/imagens/pt/')
FON = {'segoesb': 'C:/Windows/Fonts/seguisb.ttf', 'segoeb': 'C:/Windows/Fonts/segoeuib.ttf', 'segoe': 'C:/Windows/Fonts/segoeui.ttf'}
n = 'mn_cfd_cv_face00'
Q = g00.quadros(os.path.join(G, n + '.g00'))
def render(fundo, txt, fn, tam, x, y, sw, cor_c, blur):
    W, H = fundo.size
    m = Image.new('L', (W * 4, H * 4)); d = ImageDraw.Draw(m)
    f = ImageFont.truetype(FON[fn], int(tam * 4)); d.text((x * 4, y * 4), txt, font=f, fill=255, anchor='ls')
    m = m.resize((W, H), Image.LANCZOS)
    c = m.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.6)).point(lambda v: min(255, v * 2)) if sw else m
    if blur: c = c.filter(ImageFilter.GaussianBlur(blur))
    A = np.asarray(fundo).astype(np.float32).copy()
    ca = np.asarray(c, np.float32)[..., None] / 255 * (1.0 if sw else 0); ma = np.asarray(m, np.float32)[..., None] / 255
    A[..., :3] = A[..., :3] * (1 - ca) + np.array(cor_c) * ca
    A[..., :3] = A[..., :3] * (1 - ma) + 255 * ma
    return A, m
rows = []
for i, pt in ((12, 'Outros -'), (13, 'Outras -')):
    q = Q[i][1].convert('RGBA'); a = np.asarray(q).astype(np.float32)
    fundo = a.copy(); fundo[1:23, :, :3] = a[2, 80, :3]; fI = Image.fromarray(fundo.astype(np.uint8))
    # símbolo: colunas depois do traço (último bloco de colunas com tinta)
    tinta = (np.abs(a[..., :3] - fundo[..., :3]).max(-1) > 8); tinta[:2] = False; tinta[-2:] = False; tinta[:, :2] = False; tinta[:, -2:] = False
    cols = np.where(tinta.any(0))[0]
    bra = (a[..., :3].min(-1) > 170).any(0); bc = np.where(bra)[0]
    s0 = int(bc[np.where(np.diff(bc) >= 4)[0][-1] + 1])           # 1ª coluna branca do símbolo (depois do traço)
    best = None
    W0 = (a[..., :3].min(-1) > 170)[:, :s0 - 2]
    for fn, tam, x, y, cc, bl in itertools.product(FON, np.arange(11, 15.5, 0.5), np.arange(4, 8, 0.25), np.arange(15, 19, 0.25), ((33, 48, 78),), (0,)):
        A, m = render(fI, 'Other -', fn, tam, x, y, 1, cc, bl)
        M = np.asarray(m)[:, :s0 - 2] > 110
        e = 1 - (M & W0).sum() / max((M | W0).sum(), 1)
        if best is None or e < best[0]: best = (e, fn, tam, x, y, cc, bl)
    e, fn, tam, x, y, cc, bl = best; fn = 'segoesb'; print(i, 'cal', fn, tam, x, y, cc, bl, round(e, 2), 'simbolo em', s0)
    A, m = render(fI, pt, fn, tam, x, y, 1, cc, bl)
    xs = np.where(np.asarray(m).max(0) > 60)[0]; fimt = xs.max()
    # distância original entre fim do traço e símbolo
    A0, m0 = render(fI, 'Other -', fn, tam, x, y, 1, cc, bl); fim0 = np.where(np.asarray(m0).max(0) > 60)[0].max()
    s0 -= 1  # inclui a sombra à esquerda
    gap = s0 - fim0; ns = fimt + gap; L = cols.max() + 2 - s0
    sym = a[:, s0:s0 + L].copy(); smask = (np.abs(sym[..., :3] - fundo[:, s0:s0 + L, :3]).max(-1) > 2); smask[[0, -1]] = False
    reg = A[:, ns:ns + L]; reg[smask] = sym[smask]
    out = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)); out.save(OUT + '%s__%d.png' % (n, i))
    rows.append([q, Image.fromarray(np.clip(A0, 0, 255).astype(np.uint8)), out]); print('  fim', ns + L, 'de', q.width)
folha.folha(rows, (RAIZ + r'/imagens/zoom/cvother.png'), esc=5)
