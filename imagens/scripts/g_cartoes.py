import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Gera os cartões mn_mmd_info_text_* em PT: fundo limpo + texto escuro alinhado pela linha de base do inglês
import sys, os, re
sys.path.insert(0, (RAIZ + r'/imagens'))
import cartoes as C, texto, folha, numpy as np, textos_img as T
from PIL import Image
OUT = (RAIZ + r'/imagens/pt/')
TIT = dict(fn='ss3', tam=21, sx=0.95, track=-0.3)
LIN = dict(fn='ss3', tam=15, sx=0.97, track=0)
XMAX = 492
TX = [None]   # x do título (None = o do inglês)
def base_de(m):
    rows = (m > 0.5).sum(1); ys = [i for i, v in enumerate(rows) if v >= rows.max() * 0.3]
    return max(ys) + 1
def mask(txt, p, sx):
    M, _ = texto.mascara(txt, p['fn'], p['tam'], sx, p['track']); return M
def largura(txt, p, sx):
    M = mask(txt.replace('~~', ''), p, sx); xs = np.where((M > 0.3).any(0))[0]; return xs.max() - xs.min() + 1, xs.min()
def cola(a, txt, p, x0, base, cor, sx):
    riscar = None
    if '~~' in txt:
        i = txt.index('~~'); j = txt.index('~~', i + 2)
        pre, mid = txt[:i], txt[i + 2:j]; txt = txt.replace('~~', '')
        riscar = (pre, pre + mid)
    M = mask(txt, p, sx)
    xs = np.where((M > 0.3).any(0))[0]; mx0 = xs.min(); b = base_de(M)
    dx = x0 - mx0; dy = base - b
    if riscar:
        def fim(s):
            if not s.strip(): return mx0
            m = mask(s, p, sx); return np.where((m > 0.3).any(0))[0].max() + 1
        xa = fim(riscar[0]) + (4 if riscar[0].endswith(' ') else 0); xb = fim(riscar[1])
        yy = b - int(p['tam'] * 0.28)
        M = M.copy(); M[yy:yy + 1, xa:xb] = 1.0
    h, w = M.shape
    for yy in range(h):
        Y = yy + dy
        if not (0 <= Y < a.shape[0]): continue
        X0 = max(0, dx); X1 = min(a.shape[1], dx + w)
        al = M[yy, X0 - dx:X1 - dx][:, None]
        a[Y, X0:X1, :3] = a[Y, X0:X1, :3] * (1 - al) + cor * al
    return a
def quebra(par, p, larg, sx):
    out = []
    for bloco in par.split('\n'):
        cur = ''
        for w in bloco.split(' '):
            t = (cur + ' ' + w).strip()
            if cur and largura(t, p, sx)[0] > larg: out.append(cur); cur = w
            else: cur = t
        out.append(cur)
    return out
def faz(k, rows, pre='mn_mmd_info_text_', D=None, base=None):
    D = D or T.CARTOES
    n = pre + k
    q = base if base is not None else C.carrega(n); bs = [b for b in C.bandas(q) if b[0] > 12 and b[1] < q.height - 12]
    tit, l2, corpo = D[k]
    limpo = C.limpa(q) if tit else None
    a = np.asarray(C.limpa(q)).astype(np.float32)
    cor = np.array([0, 0, 0], np.float32)
    if tit is None:   # título fica (no japonês já é inglês): repõe a faixa do título original
        o = np.asarray(q).astype(np.float32); y0, y1 = bs[0][0] - 3, bs[0][1] + 4; a[y0:y1, C.PILL[0]:] = o[y0:y1, C.PILL[0]:]
    else:
        sx = TIT['sx']
        tx = TX[0] if TX[0] is not None else bs[0][2]
        while largura(tit, TIT, sx)[0] > XMAX - tx and sx > 0.6: sx -= 0.02
        a = cola(a, tit, TIT, tx, bs[0][4], cor, sx)
    # pautas: linha 2 nas primeiras faixas, corpo a partir da 1ª faixa do corpo do inglês
    slots_l2 = [60 + 20 * i for i in range(len(l2))]
    y_corpo = bs[1 + len(l2)][0] if len(bs) > 1 + len(l2) else 100
    cap = (q.height - 42 - y_corpo) // 20 + 1
    base_l = bs[1][4] - bs[1][0]   # base relativa à faixa (~12)
    for i, t in enumerate(l2):
        sx = LIN['sx']
        while largura(t, LIN, sx)[0] > XMAX - 28 and sx > 0.6: sx -= 0.02
        a = cola(a, t, LIN, 28, slots_l2[i] + base_l, cor, sx)
    def cabe(c):
        sx = LIN['sx']
        while True:
            ls = quebra(c, LIN, XMAX - 28, sx)
            if len(ls) <= cap or sx < 0.75: break
            sx -= 0.02
        return (sx if len(ls) <= cap else 0), ls
    sx, ls = cabe(corpo)
    if sx < 0.9 and '\n' in corpo:   # como na versão inglesa: o texto corre direto (mantém só as linhas em branco)
        fl = '\n\n'.join(' '.join(b.split('\n')) for b in corpo.split('\n\n'))
        sx2, ls2 = cabe(fl)
        if sx2 > sx: sx, ls = sx2, ls2
    assert sx > 0, (k, ls)
    for i, t in enumerate(ls):
        if not t.strip(): continue
        s2 = sx
        while largura(t, LIN, s2)[0] > XMAX - 28: s2 -= 0.01
        a = cola(a, t, LIN, 28, y_corpo + 20 * i + base_l, cor, s2)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    img.save(OUT + n + '.png'); rows.append([q, img]); print(k, round(sx, 2), len(ls), cap)
if __name__ == '__main__' and 'bios' in sys.argv:
    import textos_bios as TB
    D = {}
    for k, corpo in TB.B.items():
        t = T.NOMES.get(k[:4] + '0')
        D[k] = ((t[1].replace('\n', ' ') if t else None), [], corpo)
    rows = []; ruins = []
    for k in sorted(D):
        if len(sys.argv) > 2 and k not in sys.argv[2:]: continue
        try: faz(k, rows, 'mn_mmb_info_text_', D)
        except AssertionError as e: ruins.append(k); print('NAO CABE', k, e)
    print('ruins', ruins)
    for i in range(0, len(rows), 8):
        folha.folha(rows[i:i + 8], (RAIZ + r'/imagens/zoom/bios_pt_%02d.png') % (i // 8), esc=1)
elif __name__ == '__main__' and 'mmc' in sys.argv:
    import textos_mmc as TM
    TX[0] = 71
    sys.path.insert(0, (RAIZ + r'/ferramentas')); import g00
    rows = []
    for k in sorted(TM.D):
        base = None
        if k == 'm0181':   # o cartão inglês é curto (repetiu o texto do m0180): usa o molde japonês
            base = g00.quadros((JP_DIR + '/g00/mn_mmc_info_text_m0181.g00'))[0][1].convert('RGBA')
        faz(k, rows, 'mn_mmc_info_text_', TM.D, base)
    for i in range(0, len(rows), 8):
        folha.folha(rows[i:i + 8], (RAIZ + r'/imagens/zoom/mmc_pt_%d.png') % (i // 8), esc=1)
elif __name__ == '__main__':
    rows = []
    for k in T.CARTOES: faz(k, rows)
    for k in T.FICHAS: faz(k, rows, 'mn_mmb_info_text_', T.FICHAS)
    for i in range(0, len(rows), 8):
        folha.folha(rows[i:i + 8], (RAIZ + r'/imagens/zoom/cartoes_%d.png') % (i // 8), esc=1)
