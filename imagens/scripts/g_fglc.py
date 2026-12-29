import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# FGLC20A/B (bilhete) e FGLC21A/B (lista de contatos): apaga o inglês do papel e escreve o PT inclinado igual.
# JP: 私を起こさないで。さもなきゃ、あなたが、 / 風祭市立第七小学校  4年1組 学級連絡網  担任：
import numpy as np, texto, caixa as K
from PIL import Image, ImageFilter
from fglc_acha import mascara_en
from g_desenhos_util import componentes
texto.FONTES['sp'] = 'C:/Windows/Fonts/segoepr.ttf'
def preenche(e, m, it=400):
    V = e.copy(); ok = ~m
    for _ in range(it):
        if ok.all(): break
        acc = np.zeros_like(V); cnt = np.zeros(m.shape, np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            acc += np.roll(V, (dy, dx), (0, 1)) * np.roll(ok, (dy, dx), (0, 1))[..., None]; cnt += np.roll(ok, (dy, dx), (0, 1))
        nv = (~ok) & (cnt > 0); V[nv] = acc[nv] / cnt[nv][:, None]; ok |= nv
    for _ in range(6):
        a = sum(np.roll(V, (dy, dx), (0, 1)) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0))) / 5; V[m] = a[m]
    # devolve o grão do papel: ruído da vizinhança
    # grão bem leve, só de luminância (o papel da foto é liso)
    rng = np.random.default_rng(1); V[m] += rng.normal(0, 1.2, (m.sum(), 1))
    return V
def rot(a, ang, c):
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), 'L').rotate(ang, resample=Image.BICUBIC, center=c)).astype(np.float32) / 255
def linhas(M):
    rows = (M > 0.3).sum(1); on = rows > 2; out = []; y = 0
    while y < len(on):
        if on[y]:
            y2 = y
            while y2 < len(on) and on[y2]: y2 += 1
            if y2 - y > 4: out.append((y, y2))
            y = y2
        else: y += 1
    return out
ITENS = {   # região: [(texto EN da linha, texto PT, fonte)] na ordem de cima para baixo (no papel endireitado)
 'FGLC20': [((440, 200, 710, 440), [('Do not wake me up.', 'Não me acorde.', 'sp'), ('Otherwise you will', 'Senão, você vai', 'sp')])],
 'FGLC21': [((515, 5, 622, 92), [('Homeroom Teacher:', 'Prof. responsável:', 'georgiab')]),
            ((190, 50, 525, 295), [('Kazamatsuri City 7th Elementary', 'Escola Municipal nº 7 de Kazamatsuri', 'georgiab'), ('Class 4-1 Directory', 'Contatos da Turma 4-1', 'georgiab')])],
}
for n in ('FGLC20A', 'FGLC20B', 'FGLC21A', 'FGLC21B'):
    E, J, m, bg = mascara_en(n); e = np.asarray(E).astype(np.float32); H, W = m.shape
    out = e.copy(); comp = []
    for (x0, y0, x1, y1), lin in ITENS[n[:6]]:
        mm = np.zeros_like(m); mm[y0:y1, x0:x1] = m[y0:y1, x0:x1]
        if mm.sum() < 20: continue
        if n == 'FGLC20A': lin = lin[:1]
        c = ((x0 + x1) / 2, (y0 + y1) / 2)
        best = None
        for ang in np.arange(-60, 60.1, 0.5):
            r = rot(mm.astype(np.float32), ang, c); p = (r > 0.3).sum(1).astype(np.float32); v = (p ** 2).sum()
            if best is None or v > best[0]: best = (v, ang)
        ang = best[1]; R = rot(mm.astype(np.float32), ang, c); ls = linhas(R)
        print(n, (x0, y0), 'ang', ang, 'linhas', ls)
        # tinta: mediana dos pixels mais escuros do texto inglês
        ink = np.median(e[mm & ((bg - e.mean(-1)) > (bg - e.mean(-1))[mm].mean())], 0)
        Zr = np.zeros((H, W), np.float32)
        # se o detector juntou/achou linhas a mais, fica com as maiores na ordem
        ls = sorted(sorted(ls, key=lambda s: -(s[1] - s[0]))[:len(lin)])
        if lin[0][0].startswith('Class'): pass
        for (ya, yb), (en, pt, fn) in zip(ls, lin):
            seg = R[ya:yb]; xs = np.where((seg > 0.3).any(0))[0]; wE = xs.max() - xs.min() + 1; hE = yb - ya
            bb = None
            for tam in range(8, 60):
                for sx in np.arange(0.8, 1.21, 0.02):
                    M, _ = texto.mascara(en, fn, tam, sx); my, mx = np.where(M > 0.3)
                    er = abs(mx.max() - mx.min() + 1 - wE) + 2 * abs(my.max() - my.min() + 1 - hE)
                    if bb is None or er < bb[0]: bb = (er, tam, sx)
            _, tam, sx = bb
            Me, _ = texto.mascara(en, fn, tam, sx); be = K._base(Me); mye = np.where((Me > 0.3).any(1))[0]
            M, _ = texto.mascara(pt, fn, tam, sx); b = K._base(M); mx = np.where((M > 0.3).any(0))[0]
            base_y = ya + (be - mye.min())   # base da linha inglesa no papel endireitado
            # alinhado pelo começo da linha inglesa; se passar muito do fim, aperta
            Z = K.no_quadro(M, H, W, xs.min() - mx.min(), base_y - b); Zr = np.maximum(Zr, Z)
            print('   ', en, '->', pt, tam, round(sx, 2), 'larg EN', wE, 'PT', mx.max() - mx.min() + 1)
        Zb = rot(Zr, -ang, c)
        comp.append((Zb, ink))
        apag = texto.dilata(mm.astype(np.float32), 2) > 0.15
        out = preenche(out, apag) if not comp[:-1] else preenche(out, apag)
    for Zb, ink in comp:
        a = np.asarray(Image.fromarray((np.clip(Zb, 0, 1) * 255).astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32)[..., None] / 255
        a = np.clip(a ** 0.75 * 1.05, 0, 1)
        out = out * (1 - a) + ink * a
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB').save(K.OUT + n + '.png')
    ys, xs = np.where(m); bbx = (max(0, xs.min() - 30), max(0, ys.min() - 30), min(W, xs.max() + 30), min(H, ys.max() + 30)) if n[:6] == 'FGLC20' else (180, 0, 640, 310)
    a_ = E.crop(bbx); b_ = Image.open(K.OUT + n + '.png').crop(bbx); o = Image.new('RGB', (a_.width * 2 + 8, a_.height), 'red'); o.paste(a_, (0, 0)); o.paste(b_, (a_.width + 8, 0))
    o.save((RAIZ + r'/imagens/zoom/fglc_pt_%s.png') % n)
