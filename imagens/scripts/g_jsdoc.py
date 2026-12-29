import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# ef_js_doc_moji00 (33 quadros), como pedido pelo usuário: JAPONÊS ORIGINAL em cima (intacto) e o PORTUGUÊS no lugar
# da legenda cinza (o inglês torto do original sai), num tom mais claro e um pouco maior para dar para ler.
# Quadro JP 1054x100 -> tela do EN 1219x96 (centralizado: +82 px; as 4 linhas de baixo só tinham legenda).
import sys, numpy as np, caixa as K, texto
sys.path.insert(0, (RAIZ + r'/imagens')); sys.path.insert(0, (RAIZ + r'/ferramentas'))
import textos_jsdoc as TJ, g00
from PIL import Image
QE = K.quadros('ef_js_doc_moji00'); QJ = g00.quadros((JP_DIR + r'/g00/ef_js_doc_moji00.g00'))
FN, TAM, SX, TRK = 'georgiab', 21, 1.0, 0.5
COR = np.array([205., 205, 205])
def segs(mask):
    r = mask.any(1); out = []; y = 0
    while y < len(r):
        if r[y]:
            y2 = y
            while y2 < len(r) and r[y2]: y2 += 1
            if y2 - y > 5: out.append((y, y2))
            y = y2
        else: y += 1
    return out
rows = []
for i, ((_, qe), (_, qj)) in enumerate(zip(QE, QJ)):
    W, H = qe.size; Jm = np.asarray(qj.convert('RGBA')).astype(np.float32)
    al = Jm[..., 3] > 25; branco = al & (Jm[..., :3].min(-1) > 200); cinza = al & ~branco
    S = segs(cinza)                      # linhas da legenda (posição onde vai o PT)
    base = Jm.copy(); base[cinza & ~(texto.dilata(branco.astype(np.float32), 0.7) > 0.5)] = 0
    # sobra de legenda colada na letra branca: só some o que é cinza escuro
    sobra = (base[..., 3] > 0) & (base[..., :3].min(-1) < 170); base[sobra] = 0
    T = np.zeros((H, W, 4), np.float32); ox = (W - Jm.shape[1]) // 2
    T[:min(H, Jm.shape[0]), ox:ox + Jm.shape[1]] = base[:H]
    pt = TJ.L[i]; ls = pt.split('\n')
    if len(S) >= 2 and len(ls) == 1:     # duas linhas de legenda: quebra o PT no meio
        w = pt.split(' '); best = None
        for k in range(1, len(w)):
            a, b = ' '.join(w[:k]), ' '.join(w[k:]); d = abs(len(a) - len(b))
            if best is None or d < best[0]: best = (d, [a, b])
        ls = best[1]
    if len(S) == 1 and len(ls) > 1: ls = [' '.join(ls)]
    cx = ox + (np.where(cinza.any(0))[0].min() + np.where(cinza.any(0))[0].max() + 1) / 2
    Z = np.zeros((H, W), np.float32)
    for j, l in enumerate(ls):
        ya, yb = S[min(j, len(S) - 1)]
        M, _ = texto.mascara(l, FN, TAM, SX, TRK); b = K._base(texto.mascara(l.replace(',', '').replace('ç', 'c').replace('Q', 'O'), FN, TAM, SX, TRK)[0])
        # base = base da legenda original (a legenda tem ~12 px de altura de maiúscula)
        bl = ya + K._base(cinza[ya:yb].astype(np.float32)) + 3
        my = np.where((M > 0.3).any(1))[0]; dy = bl - b
        if dy + my.max() >= H - 1: dy = H - 2 - my.max()
        mx = np.where((M > 0.3).any(0))[0]
        Z = np.maximum(Z, K.no_quadro(M, H, W, int(round(cx - (mx.min() + mx.max() + 1) / 2)), dy))
    R = K.compoe(T, Z, COR, np.zeros(3), 0, 0, 0)
    im = K.img(R)
    if i == 32:   # pedido do usuário: as 3 juntas — japonês, português e o latim original pequeno embaixo (cinza, 80%)
        lat = Jm.copy(); lat[~cinza] = 0; lat[:46] = 0
        yy = np.where(lat[..., 3].max(1) > 25)[0]; xx = np.where(lat[..., 3].max(0) > 25)[0]
        Li = Image.fromarray(lat.astype(np.uint8)).crop((xx.min(), yy.min(), xx.max() + 1, yy.max() + 1))
        Li = Li.resize((int(Li.width * .8), int(Li.height * .8)), Image.LANCZOS)
        im.alpha_composite(Li, (int(round(cx - Li.width / 2)), 76))
    im.save(K.OUT + 'ef_js_doc_moji00__%d.png' % i); rows.append(im)
for part in range(0, 33, 11):
    o = Image.new('RGBA', (1219, 11 * 100), (30, 30, 36, 255))
    for j, b in enumerate(rows[part:part + 11]): o.alpha_composite(b, (0, j * 100))
    o.save((RAIZ + r'/imagens/zoom/js_pt_%d.png') % (part // 11))
print('ok')
