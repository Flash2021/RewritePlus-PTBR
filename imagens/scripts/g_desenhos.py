import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Desenhos da Sizuru (ef_sz_ms_*): apaga as legendas inglesas (traço escuro -> cor do fundo do retângulo) e escreve em PT,
# à mão (Segoe Print), com o mesmo ângulo e no mesmo espaço. Textos do JAPONÊS; nomes como no roteiro (Homem-Sardinha etc.).
import numpy as np, caixa as K, texto, folha, g00 as G00
from PIL import Image
texto.FONTES['sp'] = 'C:/Windows/Fonts/segoepr.ttf'; texto.FONTES['spb'] = 'C:/Windows/Fonts/segoeprb.ttf'
B, F = 'spb', 'sp'
# (retângulo, texto PT, ângulo (graus, anti-horário), fonte, enche: fração do retângulo)
S = {
 'ef_sz_ms_gln00': [((82, 78, 180, 388), 'Grande diagrama secreto', 72, B, 0.95), ((252, 145, 322, 176), 'Amor', 0, B, 0.9),
                    ((238, 212, 328, 246), 'Estômago', 0, B, 0.95)],
 'ef_sz_ms_iso00': [((62, 92, 160, 312), 'Isogerge', 80, B, 0.95), ((338, 100, 420, 135), 'Alga', 0, F, 0.8),
                    ((200, 192, 285, 228), 'Kuroiso', 0, F, 0.9), ((366, 235, 424, 318), 'Cheiro\nde\nmar!', 0, F, 0.9)],
 'ef_sz_ms_kiri00': [((232, 90, 320, 118), 'Biruta', 0, F, 0.8), ((245, 118, 432, 166), 'Seu Girafa', 0, B, 0.95),
                     ((207, 158, 229, 202), 'Longo', -90, F, 0.95)],
 'ef_sz_ms_kiri01': [((560, 48, 762, 116), 'Biruta', 0, F, 0.8), ((588, 112, 1008, 215), 'Seu Girafa', 0, B, 0.95),
                     ((503, 212, 552, 312), 'Longo', -90, F, 0.95)],
 'ef_sz_ms_nom00': [((74, 95, 102, 208), 'Americano', -90, B, 0.97)],
 'ef_sz_ms_sanh00': [((185, 75, 345, 99), 'Não dá pra ver a frente!', 0, F, 0.97), ((123, 88, 176, 132), 'Respira\npulmão', 0, F, 0.9),
                     ((205, 198, 272, 242), 'Sardinha', 0, F, 0.9), ((82, 265, 182, 333), 'Para você,\nque está\ncrescendo!', 0, F, 0.95),
                     ((310, 70, 432, 335), 'Cabeça-de-Sardinha', -88, B, 0.97)],
 'ef_sz_ms_sanm00': [((115, 92, 282, 113), 'Não dá pra ver a frente!', 0, F, 0.97), ((272, 100, 360, 358), 'Homem-Sardinha', -76, B, 0.97),
                     ((352, 106, 422, 337), 'O monstro da justiça forte e gentil!', -79, F, 0.97), ((76, 262, 178, 342), 'Cheio\nde DHA', 15, B, 0.9)],
 'ef_sz_ms_tag00': [((84, 128, 106, 192), 'Hoiá!', -90, F, 0.9), ((322, 132, 342, 190), 'Hoiá!', -90, F, 0.9),
                    ((150, 304, 294, 347), 'Dupla da amizade', 0, F, 0.95), ((363, 103, 417, 342), 'Tag Hoiá', -90, B, 0.95)],
}
from collections import deque
def componentes(esc):
    H, W = esc.shape; lab = np.zeros((H, W), np.int32); caixas = []; n = 0
    ys, xs = np.nonzero(esc)
    for y, x in zip(ys, xs):
        if lab[y, x]: continue
        n += 1; lab[y, x] = n; dq = deque([(y, x)]); ya = yb = y; xa = xb = x
        while dq:
            cy, cx = dq.popleft()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < H and 0 <= nx < W and esc[ny, nx] and not lab[ny, nx]:
                        lab[ny, nx] = n; dq.append((ny, nx)); ya = min(ya, ny); yb = max(yb, ny); xa = min(xa, nx); xb = max(xb, nx)
        caixas.append((ya, yb + 1, xa, xb + 1))
    return lab, caixas
def difunde(R, m, it=200):
    V = R.copy(); conhecido = ~m & ~((R[..., :3].mean(-1) < 170) & (R[..., 3] > 30))   # só fundo claro serve de fonte
    for _ in range(it):
        if conhecido.all(): break
        acc = np.zeros_like(V); cnt = np.zeros(m.shape, np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sv = np.roll(V, (dy, dx), (0, 1)); sk = np.roll(conhecido, (dy, dx), (0, 1))
            acc += sv * sk[..., None]; cnt += sk
        novo = (~conhecido) & (cnt > 0); V[novo] = acc[novo] / cnt[novo][:, None]; conhecido = conhecido | novo
    for _ in range(4):  # alisa só o miolo preenchido
        acc = sum(np.roll(V, (dy, dx), (0, 1)) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0))) / 5; V[m] = acc[m]
    R[m] = V[m]
def apaga_tudo(R, J, rects=(), folga=4):
    # cada traço escuro do inglês: se quase todo ele NÃO existe no japonês, é letra inglesa -> sai inteiro;
    # senão sai só a parte que não existe no japonês (letra encostada em linha do desenho)
    esc = (R[..., :3].mean(-1) < 150) & (R[..., 3] > 30)
    jesc = (J[..., :3].mean(-1) < 150) & (J[..., 3] > 30); jd = texto.dilata(jesc.astype(np.float32), 2) > 0.2
    lab, cx = componentes(esc); m = np.zeros(esc.shape, bool)
    INR = np.zeros(esc.shape, bool)
    for (x0, y0, x1, y1) in rects: INR[max(0, y0 - folga):y1 + folga, max(0, x0 - folga):x1 + folga] = True
    for i, (ya, yb, xa, xb) in enumerate(cx):
        c = lab[ya:yb, xa:xb] == i + 1; fora = c & ~jd[ya:yb, xa:xb]
        dentro = any(xa >= x0 - folga and xb <= x1 + folga and ya >= y0 - folga and yb <= y1 + folga for (x0, y0, x1, y1) in rects)
        if dentro or fora.sum() > 0.5 * c.sum(): m[ya:yb, xa:xb] |= c
        else: m[ya:yb, xa:xb] |= fora & INR[ya:yb, xa:xb]   # pedaço de letra grudado em linha: só dentro das áreas de legenda
    halo = texto.dilata(m.astype(np.float32), 1.5) > 0.2
    m = halo & ~(esc & ~m)
    difunde(R, m)
def escreve(R, x0, y0, x1, y1, t, ang, fn, enche):
    M, _ = texto.mascara(t, fn, 60, 1.0, 0, 70 if '\n' in t else None, alinha='centro')
    im = Image.fromarray((np.clip(M, 0, 1) * 255).astype(np.uint8), 'L').rotate(ang, expand=True, resample=Image.BICUBIC)
    bb = im.getbbox(); im = im.crop(bb)
    w, h = x1 - x0, y1 - y0; s = min(w * enche / im.width, h * enche / im.height)
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255; px = x0 + (w - im.width) // 2; py = y0 + (h - im.height) // 2
    seg = R[py:py + a.shape[0], px:px + a.shape[1]]; al = a[:seg.shape[0], :seg.shape[1], None]
    seg[..., :3] = seg[..., :3] * (1 - al); seg[..., 3:] = seg[..., 3:] * (1 - al) + 255 * al
    return round(s * 60, 1)
JP_AQUI = {'ef_sz_ms_nom00': [(78, 90, 109, 212)]}
LINHA_JP = {'ef_sz_ms_nom00': (70, 195, 125, 255)}
LIMPA = {'ef_sz_ms_nom00': [(76, 203, 94, 238), (76, 233, 93, 241)], 'ef_sz_ms_tag00': [(99, 179, 112, 189)]}
EXTRA = {'ef_sz_ms_sanm00': [(260, 90, 395, 365)], 'ef_sz_ms_sanh00': [(300, 60, 440, 345)], 'ef_sz_ms_tag00': [(68, 108, 118, 212), (308, 112, 352, 208)]}   # só para apagar
rows = []
for n, itens in S.items():
    q = K.quadros(n)[0][1].convert('RGBA'); R = np.asarray(q).astype(np.float32).copy()
    J = np.asarray(G00.quadros((JP_DIR + r'/g00/') + n + '.g00')[0][1].convert('RGBA')).astype(np.float32)
    E0 = R.copy()
    for (x0, y0, x1, y1) in JP_AQUI.get(n, ()):
        # volta ao japonês e tira dali só o texto japonês (traço que não existe no inglês); chaves e linhas ficam
        R[y0:y1, x0:x1] = J[y0:y1, x0:x1]
        sub = R[y0:y1, x0:x1]; jd = (sub[..., :3].mean(-1) < 150) & (sub[..., 3] > 30)
        e = E0[y0:y1, x0:x1]; ed = texto.dilata(((e[..., :3].mean(-1) < 150) & (e[..., 3] > 30)).astype(np.float32), 2) > 0.2
        lab, cx = componentes(jd); mm = np.zeros(jd.shape, bool)
        for i, (ya, yb, xa, xb) in enumerate(cx):
            c = lab[ya:yb, xa:xb] == i + 1
            if (c & ~ed[ya:yb, xa:xb]).sum() > 0.5 * c.sum(): mm[ya:yb, xa:xb] |= c
        mm = texto.dilata(mm.astype(np.float32), 1.5) > 0.2; mm &= ~(jd & ~mm); difunde(sub, mm)
    LJ = LINHA_JP.get(n)
    apaga_tudo(R, J, [r for (r, *_) in itens if n not in JP_AQUI] + list(JP_AQUI.get(n, ())) + EXTRA.get(n, []))
    if LJ:   # devolve a linha do desenho que existe nos dois (inglês E japonês) e que a borracha cortou
        x0, y0, x1, y1 = LJ
        dd = lambda A: texto.dilata(((A[..., :3].mean(-1) < 150) & (A[..., 3] > 30)).astype(np.float32), 0.7) > 0.3
        both = np.zeros(R.shape[:2], bool); both[y0:y1, x0:x1] = (dd(E0) & dd(J))[y0:y1, x0:x1]
        R[both] = E0[both]
        sub = R[y0:y1, x0:x1]; dk = (sub[..., :3].mean(-1) < 150) & (sub[..., 3] > 30); lab, cx = componentes(dk); mm = np.zeros(dk.shape, bool)
        for i, (ya, yb, xa, xb) in enumerate(cx):
            c = lab[ya:yb, xa:xb] == i + 1
            if c.sum() < 80: mm[ya:yb, xa:xb] |= c
        mm = texto.dilata(mm.astype(np.float32), 1.5) > 0.2; mm &= ~(dk & ~mm); difunde(sub, mm)
    for (x0, y0, x1, y1) in LIMPA.get(n, ()):   # restos miúdos: tudo que é escuro sai
        sub = R[y0:y1, x0:x1]; dk = (sub[..., :3].mean(-1) < 200) & (sub[..., 3] > 10)
        mm = texto.dilata(dk.astype(np.float32), 1) > 0.1; difunde(sub, mm)
    L = K.img(R.copy())
    tams = [escreve(R, *r, t, a, f, e) for (r, t, a, f, e) in itens]
    im = K.img(R); im.save(K.OUT + n + '.png'); print(n, tams)
    def fu(x):
        b = Image.new('RGBA', x.size, (200, 200, 200, 255)); b.alpha_composite(x.convert('RGBA'))
        return b if b.width < 600 else b.resize((b.width // 2, b.height // 2))
    rows.append([fu(q), fu(L), fu(im)])
folha.folha(rows[:4], (RAIZ + r'/imagens/zoom/des_pt_0.png'), esc=1)
folha.folha(rows[4:], (RAIZ + r'/imagens/zoom/des_pt_1.png'), esc=1)
