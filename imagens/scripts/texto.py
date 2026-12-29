import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Renderizador de texto calibrado pelo original - Rewrite+ PT-BR
# Recria o texto inglês com fonte/tamanho/contorno/brilho, mede o estilo do original e aplica no PT.
import os, sys, itertools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

F = (RAIZ + r'/imagens/fontes/')
W = r'C:/Windows/Fonts/'
FONTES = {
    'ss3': F + 'SourceSans3-Regular.ttf', 'ss3sb': F + 'SourceSans3-Semibold.ttf', 'ss3b': F + 'SourceSans3-Bold.ttf',
    'ss3sbi': F + 'SourceSans3-SemiboldIt.ttf', 'ss3bi': F + 'SourceSans3-BoldIt.ttf',
    'segoe': W + 'segoeui.ttf', 'segoesb': W + 'seguisb.ttf', 'segoeb': W + 'segoeuib.ttf', 'timesb': W + 'timesbd.ttf', 'georgiab': W + 'georgiab.ttf', 'ink': W + 'Inkfree.ttf',
}
_cache = {}
def fonte(nome, tam):
    k = (nome, tam)
    if k not in _cache: _cache[k] = ImageFont.truetype(FONTES.get(nome, nome), tam)
    return _cache[k]

SS = 4  # supersampling

PITCH = {}
SIMB = {'☆': 'C:/Windows/Fonts/seguisym.ttf', '★': 'C:/Windows/Fonts/seguisym.ttf', '♪': 'C:/Windows/Fonts/seguisym.ttf', '※': 'C:/Windows/Fonts/msgothic.ttc', '←': 'C:/Windows/Fonts/seguisym.ttf', '↑': 'C:/Windows/Fonts/seguisym.ttf'}
def mascara(txt, nome, tam, sx=1.0, track=0.0, pitch=None, alinha='esq', peso=0.0):
    """Máscara float (0..1) do texto, bem justa, com escala horizontal sx e espaçamento extra track (px).
    Com '\n': várias linhas, uma a cada 'pitch' px (topo da fonte), alinhadas à esquerda/centro."""
    if '\n' in txt:
        ls = [mascara(l, nome, tam, sx, track, peso=peso)[0] for l in txt.split('\n')]
        p = pitch or round(tam * 1.2)
        h = p * (len(ls) - 1) + max(m.shape[0] for m in ls); w = max(m.shape[1] for m in ls)
        out = np.zeros((h, w), np.float32)
        for i, m in enumerate(ls):
            x = 0 if alinha == 'esq' else (w - m.shape[1]) // 2
            out[i * p:i * p + m.shape[0], x:x + m.shape[1]] = np.maximum(out[i * p:i * p + m.shape[0], x:x + m.shape[1]], m)
        return out, 4
    f = fonte(nome, tam * SS)
    asc, desc = f.getmetrics()
    larg = int(sum(f.getlength(c) for c in txt) + abs(track) * SS * len(txt) + 8 * SS + tam * SS)
    im = Image.new('L', (max(larg, 8), asc + desc + 8 * SS), 0)
    d = ImageDraw.Draw(im)
    if any(c in SIMB for c in txt) and track == 0: track = 1e-9
    if track == 0:
        d.text((4 * SS, 4 * SS), txt, font=f, fill=255)
    else:
        x = 4 * SS
        for c in txt:
            ff = f
            if c in SIMB:
                ff = ImageFont.truetype(SIMB[c], int(f.size * 0.85)); yy = 4 * SS + int(f.size * 0.12)
            else: yy = 4 * SS
            d.text((x, yy), c, font=ff, fill=255); x += ff.getlength(c) + track * SS
    bb = im.getbbox()
    if bb is None: return np.zeros((1, 1)), 0
    # mantém a linha de base: devolve também o topo da caixa relativo ao topo da fonte
    im = im.crop((bb[0], 0, bb[2], im.height))
    nw = max(1, round(im.width * sx / SS)); nh = max(1, round(im.height / SS))
    im = im.resize((nw, nh), Image.LANCZOS)
    a = np.asarray(im, dtype=np.float32) / 255.0
    if peso:
        a = np.pad(a, 1); a = np.clip(a + (dilata(a, 1) - a) * peso, 0, 1)
    return a, 4  # 4 px de margem no topo (antes da escala vertical: 4*SS/SS)

def dilata(a, r):
    if r <= 0: return a
    im = Image.fromarray((a * 255).astype(np.uint8))
    rr = int(np.ceil(r))
    im = im.filter(ImageFilter.MaxFilter(2 * rr + 1)) if rr >= 1 else im
    b = np.asarray(im, dtype=np.float32) / 255.0
    if r != rr:  # raio fracionário: mistura
        b = a + (b - a) * (r / rr)
    return b

def borra(a, g):
    if g <= 0: return a
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(g)), dtype=np.float32) / 255.0

def compoe(M, est, pad):
    """M = máscara do miolo (já com margem pad). est: dict cf, co, r, cg, g, sg, ca(alfa do miolo), oa.
    Devolve RGBA float (h,w,4) com alfa pré-multiplicado desfeito."""
    h, w = M.shape
    layers = []
    if est.get('sg', 0) > 0:
        base = dilata(M, est.get('gr', est.get('r', 0)))
        G = np.clip(borra(base, est['g']) * est['sg'], 0, 1)
        if est.get('gx') or est.get('gy'):
            G = np.roll(np.roll(G, est.get('gy', 0), 0), est.get('gx', 0), 1)
        layers.append((np.array(est['cg'], np.float32), G))
    if est.get('r', 0) > 0:
        O = np.clip(dilata(M, est['r']) * est.get('oa', 1.0), 0, 1)
        if est.get('ob', 0) > 0: O = np.clip(borra(O, est['ob']), 0, 1)
        layers.append((np.array(est['co'], np.float32), O))
    layers.append((np.array(est['cf'], np.float32), M * est.get('ca', 1.0)))
    rgb = np.zeros((h, w, 3), np.float32); al = np.zeros((h, w), np.float32)
    for c, a in layers:
        rgb = c[None, None, :] * a[..., None] + rgb * (1 - a[..., None])
        al = a + al * (1 - a)
    with np.errstate(invalid='ignore', divide='ignore'):
        pass
    return rgb, al  # rgb pré-multiplicado

def para_imagem(rgb, al):
    with np.errstate(invalid='ignore', divide='ignore'):
        c = np.where(al[..., None] > 0, rgb / np.maximum(al[..., None], 1e-6), 0)
    out = np.dstack([np.clip(c, 0, 255), np.clip(al * 255, 0, 255)]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')

def sobre(fundo, rgb, al, x, y):
    """Cola (rgb pré-multiplicado, al) sobre a imagem RGBA 'fundo' na posição x,y."""
    F_ = np.asarray(fundo.convert('RGBA'), np.float32).copy()
    h, w = al.shape
    H, Wd = F_.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(Wd, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return fundo
    a = al[y0 - y:y1 - y, x0 - x:x1 - x]; c = rgb[y0 - y:y1 - y, x0 - x:x1 - x]
    fa = F_[y0:y1, x0:x1, 3] / 255.0; fc = F_[y0:y1, x0:x1, :3] * fa[..., None]
    na = a + fa * (1 - a); nc = c + fc * (1 - a[..., None])
    with np.errstate(invalid='ignore', divide='ignore'):
        F_[y0:y1, x0:x1, :3] = np.where(na[..., None] > 0, nc / np.maximum(na[..., None], 1e-6), 0)
    F_[y0:y1, x0:x1, 3] = na * 255
    return Image.fromarray(np.clip(F_, 0, 255).astype(np.uint8), 'RGBA')

def bloco(txt, fn, tam, sx, track, pad):
    M, top = mascara(txt, fn, tam, sx, track)
    M = np.pad(M, pad)
    return M, top

def calibra(orig, txt, fontes=('ss3', 'ss3sb', 'ss3b', 'segoe', 'segoesb', 'segoeb'), tams=None, sxs=(0.85, 0.9, 0.95, 1.0, 1.05),
            rs=(0, 1, 1.5, 2, 3), fundo=None, alvo=None, pitches=(None,), tracks=(0,), tol=0.05, pesos=(0,)):
    """Acha fonte/tamanho/escala/contorno/entrelinha comparando com o original.
    alvo: função RGBA(float 0..255) -> máscara do MIOLO da letra (compara só o miolo, sem contorno)."""
    O_ = np.asarray(orig.convert('RGBA'), np.float32)
    A = O_[..., 3] / 255.0
    if alvo is not None:
        A = alvo(O_).astype(np.float32); rs = (0,)
    ys, xs = np.where(A > 0.5)
    oh = ys.max() - ys.min() + 1; ow = xs.max() - xs.min() + 1
    Oc = A[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    if tams is None: tams = range(max(8, int(oh * 0.8)), int(oh * 2.2) + 2)
    multi = '\n' in txt
    melhor = None
    for fn in fontes:
        for tam in tams:
            for r, sx, pit, trk, pe in itertools.product(rs, sxs, pitches, tracks, pesos):
                M, _ = mascara(txt, fn, tam, sx, trk, pit, peso=pe)
                P = dilata(np.pad(M, 4), r) if r else np.pad(M, 4)
                py, px = np.where(P > 0.5)
                if len(py) == 0: continue
                ph = py.max() - py.min() + 1; pw = px.max() - px.min() + 1
                if abs(ph - oh) > (3 if multi else 2) or abs(pw - ow) > max(3, ow * tol): continue
                Pc = P[py.min():py.max() + 1, px.min():px.max() + 1]
                hh = max(Pc.shape[0], Oc.shape[0]) + 2; ww = max(Pc.shape[1], Oc.shape[1]) + 2
                Pz = np.zeros((hh, ww), np.float32); Pz[1:1 + Pc.shape[0], 1:1 + Pc.shape[1]] = Pc
                Pz = borra(Pz, 0.7)
                v = -1
                for oy in (0, 1, 2):
                    for ox in (0, 1, 2):
                        Oz = np.zeros((hh, ww), np.float32)
                        h2 = min(Oc.shape[0], hh - oy); w2 = min(Oc.shape[1], ww - ox)
                        Oz[oy:oy + h2, ox:ox + w2] = Oc[:h2, :w2]
                        Oz = borra(Oz, 0.7)
                        v = max(v, float((Pz * Oz).sum() / (np.sqrt((Pz ** 2).sum() * (Oz ** 2).sum()) + 1e-6)))
                if melhor is None or v > melhor[0]: melhor = (v, fn, tam, sx, r, pit, trk, pe)
    return melhor

def _caixa(a, lim=0.5):
    ys, xs = np.where(a > lim)
    return ys.min(), xs.min(), ys.max() + 1, xs.max() + 1

def estilo(orig, txt, cal, pad=10):
    """Mede cores do miolo/contorno e o brilho externo do original, dado o resultado de calibra()."""
    iou, fn, tam, sx, r = cal[:5]
    pit = cal[5] if len(cal) > 5 else None; trk = cal[6] if len(cal) > 6 else 0; pe = cal[7] if len(cal) > 7 else 0
    O = np.asarray(orig.convert('RGBA'), np.float32)
    A = O[..., 3] / 255.0
    M, _ = mascara(txt, fn, tam, sx, trk, pit, peso=pe); M = np.pad(M, pad)
    Od = dilata(M, r) if r else M
    y0, x0, y1, x1 = _caixa(Od); oy0, ox0, oy1, ox1 = _caixa(A)
    dy, dx = oy0 - y0, ox0 - x0  # deslocamento da máscara para o quadro
    H, Wd = A.shape
    def no_quadro(m):
        z = np.zeros((H, Wd), np.float32); h, w = m.shape
        ys0, xs0 = max(0, dy), max(0, dx); ys1, xs1 = min(H, dy + h), min(Wd, dx + w)
        z[ys0:ys1, xs0:xs1] = m[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]; return z
    Mq = no_quadro(M); Oq = no_quadro(Od)
    sel = (Mq > 0.8) & (A > 0.9)
    cf = np.percentile(O[sel][:, :3], 80, axis=0) if sel.sum() > 5 else O[A > 0.9][:, :3].max(0)
    selo = (Oq > 0.5) & (Mq < 0.15) & (A > 0.5)
    co = np.median(O[selo][:, :3], 0) if selo.sum() > 5 else cf
    oa = float(np.median(A[selo])) if selo.sum() > 5 else 1.0
    est = {'fn': fn, 'tam': tam, 'sx': sx, 'r': r, 'pitch': pit, 'track': trk, 'peso': pe, 'cf': cf, 'co': co, 'oa': min(1.0, oa + 0.02), 'sg': 0}
    # brilho/sombra fora do contorno
    fora = (Oq < 0.05)
    if (A[fora] > 0.03).sum() > 10:
        melhor = None
        cg = np.median(O[fora & (A > 0.05)][:, :3], 0)
        for g in (1, 1.5, 2, 3, 4, 5, 6):
            for gx, gy in ((0, 0), (1, 1), (2, 2), (1, 0), (0, 1)):
                Gm = borra(dilata(M, r), g); Gm = np.roll(np.roll(Gm, gy, 0), gx, 1); Gq = no_quadro(Gm)
                m = fora & (Gq > 0.01)
                if m.sum() < 5: continue
                sg = float((A[m] * Gq[m]).sum() / ((Gq[m] ** 2).sum() + 1e-6))
                err = float(((np.clip(Gq * sg, 0, 1) - A) ** 2)[fora].sum())
                if melhor is None or err < melhor[0]: melhor = (err, g, sg, gx, gy)
        if melhor:
            _, g, sg, gx, gy = melhor
            est.update({'g': g, 'sg': sg, 'cg': cg, 'gx': gx, 'gy': gy, 'gr': r})
    # onde a máscara (sem margem) começa no quadro: referência de alinhamento
    my0, mx0, my1, mx1 = _caixa(M)
    est['pos'] = (dx, dy)                  # máscara com pad colocada em (dx,dy)
    est['caixa'] = (mx0 + dx, my0 + dy, mx1 + dx, my1 + dy)  # miolo do texto inglês no quadro
    est['pad'] = pad
    return est

def desenha(txt, est, tam_quadro, alinha='esq', fundo=None, sx=None, x=None):
    """Texto PT no estilo medido. alinha: 'esq' (mesmo x inicial), 'centro' (mesmo centro), 'dir'."""
    pad = est['pad']
    M, _ = mascara(txt, est['fn'], est['tam'], sx or est['sx'], est.get('track', 0), est.get('pitch'), est.get('alinha_l', 'esq'), est.get('peso', 0)); M = np.pad(M, pad)
    rgb, al = compoe(M, est, pad)
    my0, mx0, my1, mx1 = _caixa(M)
    ex0, ey0, ex1, ey1 = est['caixa']
    dy = est['pos'][1]
    if x is not None: dx = x - mx0
    elif alinha == 'esq': dx = ex0 - mx0
    elif alinha == 'dir': dx = ex1 - mx1
    else: dx = round((ex0 + ex1) / 2 - (mx0 + mx1) / 2)
    base = fundo if fundo is not None else Image.new('RGBA', tam_quadro, (0, 0, 0, 0))
    return sobre(base, rgb, al, dx, dy), (mx1 - mx0)

def erro(orig, img):
    a = np.asarray(orig.convert('RGBA'), np.float32); b = np.asarray(img.convert('RGBA'), np.float32)
    pa = a[..., :3] * a[..., 3:4] / 255; pb = b[..., :3] * b[..., 3:4] / 255
    return float(np.abs(pa - pb).mean() + np.abs(a[..., 3] - b[..., 3]).mean())

def refina(orig, txt, est, passos=2):
    """Ajusta oa/ob/sg/g e um deslocamento de 1 px comparando o inglês recriado com o original."""
    melhor = (erro(orig, desenha(txt, est, orig.size)[0]), dict(est))
    for _ in range(passos):
        base = melhor[1]
        cands = []
        for oa in (base['oa'] * 0.8, base['oa'], min(1, base['oa'] * 1.25)):
            for ob in (0, 0.4, 0.7):
                cands.append({'oa': oa, 'ob': ob})
        if base.get('sg', 0) > 0:
            for k in (0.7, 1.3):
                cands.append({'sg': base['sg'] * k})
            for g in (base['g'] * 0.7, base['g'] * 1.4):
                cands.append({'g': g})
        for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            cands.append({'caixa': (base['caixa'][0] + ddx, base['caixa'][1] + ddy, base['caixa'][2] + ddx, base['caixa'][3] + ddy),
                          'pos': (base['pos'][0] + ddx, base['pos'][1] + ddy)})
        for c in cands:
            e = dict(base); e.update(c)
            err = erro(orig, desenha(txt, e, orig.size)[0])
            if err < melhor[0]: melhor = (err, e)
    return melhor[1], melhor[0]
