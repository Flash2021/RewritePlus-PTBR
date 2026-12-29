# -*- coding: utf-8 -*-
"""Frases vermelhas do ys00_en: rastreia cada linha inglesa quadro a quadro (afim
fonte->tela por ECC contra a máscara do vermelho inglês) e desenha a linha em
português com o mesmo movimento, a mesma revelação e o mesmo estilo."""
import os, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

AQUI = os.path.dirname(os.path.abspath(__file__))
VID = os.path.dirname(AQUI)
FONTE = os.path.join(VID, 'fontes', 'CoelacanthSemibd.otf')
S = 128            # tamanho da fonte no espaço da fonte
PAD = 60
H, W = 720, 1280
VERM = os.path.join(VID, 'analise', 'ys00_vermelho.npy')

# nome, EN, PT, anc (quadro âncora), banda [x0,y0,x1,y1,meia-espessura] (linha central
# aproximada no quadro âncora), modo ('cheio' = linha inteira visível no âncora,
# 'inicio' = só o começo), alinhamento do PT ('l','c'), grupo (PT distribuído)
ITENS = [
    dict(n='r1a', en="You and I... We're like white and black,", pt="Você e eu somos branco e preto,", anc=700, banda=[40, 195, 810, 45, 38]),
    dict(n='r1b', en="front and back,", pt="cara e coroa,", anc=700, banda=[640, 145, 955, 85, 30]),
    dict(n='r1c', en="light and darkness.", pt="luz e trevas.", anc=700, banda=[725, 225, 1100, 150, 30]),
    dict(n='r2a', en="Either I crush you, or you destroy me.", pt="Ou eu te esmago, ou você me esmaga...", anc=700, banda=[75, 500, 1205, 255, 42], lider='r2b'),
    dict(n='r2b', en="That's all there's to it.", pt="É só isso.", anc=700, banda=[372, 525, 975, 400, 38], al='c'),
    dict(n='r3', en="And you'd better book a bed in the hospital", pt="E pode se preparar pra um on the bed in hospital", anc=1083, banda=[725, 135, 725, 720, 60], modo='inicio', fim=[1240, 720, 0, 720, 560, 60]),
    dict(n='r4a', en="Yeah, so you better brace yourself.", pt="É, então se prepara...", anc=1340, banda=[140, 72, 1140, 72, 40], al='c'),
    dict(n='r4b', en="I'll make you drown...", pt="Em ten minutes eu te afundo...", anc=1340, banda=[320, 145, 965, 145, 32], al='c'),
    dict(n='r5a', en="in a", grupo='r5', anc=1450, banda=[125, 135, 305, 135, 30], al='c'),
    dict(n='r5b', en="sea", grupo='r5', anc=1450, banda=[148, 215, 290, 215, 25], al='c'),
    dict(n='r5c', en="of", grupo='r5', anc=1450, banda=[170, 293, 268, 293, 30], al='c'),
    dict(n='r5d', en="your", grupo='r5', anc=1450, banda=[105, 378, 330, 378, 30], al='c'),
    dict(n='r5e', en="own", grupo='r5', anc=1450, banda=[120, 455, 322, 455, 25], al='c'),
    dict(n='r5f', en="blood", grupo='r5', anc=1450, banda=[90, 535, 360, 535, 30], al='c'),
    dict(n='r6a', en='"Never believe anyone"', pt='"A vida é bela"', anc=2055, banda=[35, 165, 1190, 320, 75]),
    dict(n='r6b', en="who says", pt="é tudo", anc=2118, banda=[290, 358, 590, 395, 35]),
    dict(n='r6c', en='"Life is beautiful".', pt='"mentira".', anc=2118, banda=[600, 372, 1240, 445, 62]),
    dict(n='r7a', en='All "outlaws"', pt='Todo "fora da lei"', encolhe=True, anc=2235, banda=[60, 215, 725, 288, 72]),
    dict(n='r7b', en="wear", pt="usa", anc=2235, banda=[722, 322, 880, 335, 32], al='c'),
    dict(n='r7c', en='"leather jackets".', pt='"jaqueta de couro".', anc=2271, banda=[460, 320, 1238, 468, 70]),
    dict(n='r8a', en="I don't live in that beef bowl place,", pt="Aquela lanchonete de gyudon", anc=2410, banda=[2, 256, 1265, 256, 38], al='c', lider='r8b'),
    dict(n='r8b', en="okay?!", pt="não é minha casa!", anc=2420, banda=[380, 350, 900, 350, 70], al='c', por_quadro=True),
    dict(n='r9a', en="I", pt="Eu", grupo='r9x', anc=3260, banda=[360, 150, 400, 150, 30], al='c', lider='r9b', escala_lider=True),
    dict(n='r9b', en="lost", pt="perdi", grupo='r9x', anc=3260, banda=[320, 258, 445, 258, 35], al='c'),
    dict(n='r9c', en="everything...", pt="tudo,", grupo='r9x', anc=3260, banda=[190, 365, 600, 365, 40], al='c'),
    dict(n='r9d', en="And that", pt="e ali", grupo='r9y', anc=3260, banda=[745, 100, 1050, 100, 38], al='c'),
    dict(n='r9e', en="is my", pt="foi o", grupo='r9y', anc=3260, banda=[795, 212, 990, 212, 35], al='c'),
    dict(n='r9f', en="origin", pt="meu", grupo='r9y', anc=3260, banda=[795, 318, 1000, 318, 35], al='c'),
    dict(n='r9g', en="story.", pt="começo.", grupo='r9y', anc=3260, banda=[805, 422, 995, 422, 35], al='c', lider='r9f'),
    dict(n='r10', en="WHAAAAAAAAAAAAAAAT IS YOOOOOOOOOOOOOUTHHHHH?!?!?!", pt="O QUE ÉÉÉÉÉÉÉÉÉÉÉ A JUVENTUUUUUUUUUUUDE?!!!!", anc=3672, banda=[50, 270, 1280, 270, 110], modo='inicio', fim=[3845, 0, 270, 1280, 270, 110]),
]
GRUPOS = {
    'r5': ["num", "mar", "de", "sangue."],
}

_f = {}
KS = {}   # esticamento ao longo do texto (âncora final)
def fonte(t=S):
    if t not in _f:
        _f[t] = ImageFont.truetype(FONTE, t)
    return _f[t]

def render(txt, t=S):
    """máscara float (0..1) do texto no espaço da fonte; devolve (img, x_tinta0, x_tinta1, y_base)"""
    f = fonte(t)
    asc, desc = f.getmetrics()
    w = int(f.getlength(txt)) + 2 * PAD
    h = asc + desc + 2 * PAD
    im = Image.new('L', (w, h))
    ImageDraw.Draw(im).text((PAD, PAD + asc), txt, font=f, fill=255, anchor='ls')
    a = np.asarray(im, np.float32) / 255
    cols = np.where(a.max(0) > 0.3)[0]; rows = np.where(a.max(1) > 0.3)[0]
    return a, int(cols.min()), int(cols.max()), PAD + asc, int(rows.min()), int(rows.max())

def vermelho(n, _cache={}):
    if 'v' not in _cache:
        _cache['v'] = np.load(VERM, mmap_mode='r')
    return np.unpackbits(_cache['v'][n])[:H * W].reshape(H, W).astype(np.float32)

def init_banda(item, M):
    x0, y0, x1, y1, th = item['banda']
    u = np.array([x1 - x0, y1 - y0], float); L = np.linalg.norm(u); u /= L
    v = np.array([-u[1], u[0]])
    ys, xs = np.where(M > 0)
    P = np.stack([xs - x0, ys - y0], 1).astype(float)
    s = P @ u; t = P @ v
    sel = (np.abs(t) < th) & (s > -40) & (s < L + 40)
    s, t = s[sel], t[sel]
    if len(s) < 50:
        raise RuntimeError('banda vazia ' + item['n'])
    # refina o ângulo por PCA
    Q = np.stack([s, t], 1); Q = Q - Q.mean(0)
    w_, V = np.linalg.eigh(Q.T @ Q)
    d = V[:, 1]
    if d[0] < 0: d = -d
    ang = np.arctan2(d[1], d[0])
    u2 = np.cos(ang) * u + np.sin(ang) * v; v2 = np.array([-u2[1], u2[0]])
    P2 = np.stack([xs[sel] - x0, ys[sel] - y0], 1).astype(float)
    s2 = P2 @ u2; t2 = P2 @ v2
    return u2, v2, np.array([x0, y0], float), np.percentile(s2, [0.5, 99.5]), np.percentile(t2, [1, 99])

def afim_inicial(item, M, tpl):
    a, tx0, tx1, yb, ty0, ty1 = tpl
    u, v, O, (smin, smax), (tmin, tmax) = init_banda(item, M)
    sv = (tmax - tmin) / max(ty1 - ty0, 1)
    if item.get('modo', 'cheio') == 'cheio':
        su = (smax - smin) / max(tx1 - tx0, 1)
    else:
        su = sv
    tc = (tmin + tmax) / 2; yc = (ty0 + ty1) / 2
    # tela = O + u*(su*(x-tx0)+smin) + v*(sv*(y-yc)+tc)
    A = np.zeros((2, 3))
    A[:, 0] = u * su; A[:, 1] = v * sv
    A[:, 2] = O + u * (smin - su * tx0) + v * (tc - sv * yc)
    return A

def h3(A):
    A = np.asarray(A, np.float64)
    return A if A.shape == (3, 3) else np.vstack([A, [0, 0, 1]])

def ecc(tplimg, M, A, modo='homog', it=80, sig=2.0):
    """refina A (3x3, fonte->tela). ECC do OpenCV: input(warp(x)) ~ template(x)"""
    tb = cv2.GaussianBlur(tplimg, (0, 0), sig)
    mb = cv2.GaussianBlur(M, (0, 0), sig)
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, it, 1e-5)
    A = h3(A)
    try:
        if modo == 'homog':
            r, w = cv2.findTransformECC(tb, mb, A.astype(np.float32), cv2.MOTION_HOMOGRAPHY, crit, None, 1)
            w = w.astype(np.float64)
        else:
            mt = cv2.MOTION_AFFINE if modo == 'afim' else cv2.MOTION_TRANSLATION
            r, w = cv2.findTransformECC(tb, mb, A[:2].astype(np.float32), mt, crit, None, 1)
            w = h3(w)
    except cv2.error:
        return None, -1
    return w / w[2, 2], float(r)

def visibilidade(tplimg, tx0, tx1, M, A, nseg=24):
    """fração do texto (por segmento ao longo de x) coberta pelo vermelho; NaN se fora da tela"""
    h, w = tplimg.shape
    A = h3(A)
    R = cv2.warpPerspective(M, A, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    V = cv2.warpPerspective(np.ones_like(M), A, (w, h), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP)
    T = tplimg > 0.5
    out = np.full(nseg, np.nan)
    ed = np.linspace(tx0, tx1 + 1, nseg + 1).astype(int)
    for k in range(nseg):
        t = T[:, ed[k]:ed[k + 1]]; vv = V[:, ed[k]:ed[k + 1]] > 0
        den = (t & vv).sum()
        if den > 0.5 * max(t.sum(), 1) and den > 5:
            out[k] = float((R[:, ed[k]:ed[k + 1]] * (t & vv)).sum() / den)
    return out


def rastreia(item, quadros=None, log=print):
    """-> dict quadro -> (H 3x3 fonte->tela, r, vis[24])"""
    tpl = render(item['en'])
    img, tx0, tx1 = tpl[0], tpl[1], tpl[2]
    a = item['anc']
    M = vermelho(a)
    A = afim_inicial(item, M, tpl)
    A1, r1 = ecc(img, M, A, 'afim')
    if A1 is None: raise RuntimeError('ECC falhou no âncora ' + item['n'])
    Hh, r = ecc(img, M, A1, 'homog')
    if Hh is None or r < r1 - 0.02: Hh, r = A1, r1
    res = {a: (Hh, r, visibilidade(img, tx0, tx1, M, Hh))}
    pegada = (cv2.dilate((img > 0.2).astype(np.uint8), np.ones((9, 9), np.uint8))).astype(np.float32)
    for passo in (1, -1):
        Hp, Hpp = Hh, None
        n = a + passo; ruins = 0
        while 400 <= n <= 3900:
            Mn = vermelho(n)
            pred = Hp if Hpp is None else Hp @ np.linalg.inv(Hpp) @ Hp   # velocidade constante
            if item.get('por_quadro'):
                try:
                    Ab = afim_inicial(item, Mn, tpl); A1b, r1b = ecc(img, Mn, Ab, 'afim', it=60)
                    if A1b is not None and r1b > 0.4: pred = A1b
                except RuntimeError:
                    pass
            if not np.all(np.isfinite(pred)) or abs(np.linalg.det(pred[:2, :2])) < 1e-3: pred = Hp
            msk = cv2.warpPerspective(pegada, pred, (W, H)) > 0
            msk = cv2.dilate(msk.astype(np.uint8), np.ones((41, 41), np.uint8))
            Mm = Mn * msk
            if Mm.sum() < 200:
                ruins += 1; vis = np.zeros(24)
                res[n] = (pred, -1, vis)
            else:
                H2, r2 = ecc(img, Mm, pred, 'homog', it=60)
                if H2 is None or r2 < 0.2:
                    A2, ra = ecc(img, Mm, pred, 'afim', it=60)
                    if A2 is not None and ra > (r2 if H2 is not None else -1): H2, r2 = A2, ra
                if H2 is None: H2, r2 = pred, -1
                vis = visibilidade(img, tx0, tx1, Mn, H2)
                res[n] = (H2, r2, vis)
                ruins = ruins + 1 if (np.nanmean(vis) if np.isfinite(vis).any() else 0) < 0.12 else 0
                Hpp, Hp = Hp, H2
            if ruins >= 4:
                for k in range(4): res.pop(n - passo * k, None)
                break
            n += passo
    log('%s: %d-%d (%d quadros), r médio %.2f' % (item['n'], min(res), max(res), len(res), np.mean([v[1] for v in res.values()])))
    return res


def segue_lider(item, res_lider):
    """linha presa a outra (grupo rígido): H(n) = H_l(n) inv(H_l(anc)) H_proprio(anc)"""
    tpl = render(item['en']); img, tx0, tx1 = tpl[0], tpl[1], tpl[2]
    a = item['anc']; M = vermelho(a)
    A = afim_inicial(item, M, tpl)
    A1, r1 = ecc(img, M, A, 'afim')
    Hh, r = ecc(img, M, A1, 'homog')
    if Hh is None or r < r1 - 0.02: Hh = A1
    base = np.linalg.inv(res_lider[a][0]) @ Hh
    out = {}
    for n, (Hl, rl, vl) in res_lider.items():
        Hn = Hl @ base
        out[n] = (Hn, rl, visibilidade(img, tx0, tx1, vermelho(n), Hn))
    return out


GRUPOS_MOV = {
    'g3': (['r3'], 1041, 1277),
    'g4': (['r4a', 'r4b'], 1289, 1383),
    'g5': (['r5a', 'r5b', 'r5c', 'r5d', 'r5e', 'r5f'], 1395, 1482),
    'g67': (['r6a', 'r6b', 'r6c', 'r7a', 'r7b', 'r7c'], 1970, 2363),
    'g8': (['r8a', 'r8b'], 2410, 2851),
    'g9': (['r9a', 'r9b', 'r9c', 'r9d', 'r9e', 'r9f', 'r9g'], 2947, 3403),
    'g10': (['r10'], 3666, 3874),
}

def H_ancora(item):
    tpl = render(item['en']); img = tpl[0]
    M = vermelho(item['anc'])
    A = afim_inicial(item, M, tpl)
    A1, r1 = ecc(img, M, A, 'afim')
    if A1 is None: return h3(A), -1
    Hh, r = ecc(img, M, A1, 'homog')
    if Hh is None or r < r1 - 0.02: return A1, r1
    return Hh, r

def passo_ecc(Mp, Mn):
    """movimento afim do quadro anterior para o atual (tela->tela): Mn(G x) ~ Mp(x)"""
    if Mp.sum() < 100 or Mn.sum() < 100:
        return np.eye(3), -1
    a = cv2.resize(Mp, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    b = cv2.resize(Mn, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    a = cv2.GaussianBlur(a, (0, 0), 1.5); b = cv2.GaussianBlur(b, (0, 0), 1.5)
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 100, 1e-5)
    best = (np.eye(3), -1)
    # palpite por correlação de fase (translação)
    (dx, dy), _ = cv2.phaseCorrelate(a.astype(np.float64), b.astype(np.float64))
    for ini in ([[1, 0, 0], [0, 1, 0]], [[1, 0, dx], [0, 1, dy]]):
        try:
            r, w = cv2.findTransformECC(a, b, np.array(ini, np.float32), cv2.MOTION_AFFINE, crit, None, 1)
        except cv2.error:
            continue
        if r > best[1]:
            G = h3(w); G[0, 2] *= 2; G[1, 2] *= 2
            best = (G, float(r))
    return best

def movimento_grupo(ini, fim, log=print):
    """G[n] (3x3, tela->tela) com G[ini] = I, encadeando quadro a quadro"""
    G = {ini: np.eye(3)}; rs = {}
    Mp = vermelho(ini)
    for n in range(ini + 1, fim + 1):
        Mn = vermelho(n)
        g, r = passo_ecc(Mp, Mn)
        G[n] = g @ G[n - 1]; rs[n] = r
        Mp = Mn
    return G, rs

def rastreia_grupo(nome, log=print):
    nomes, ini, fim = GRUPOS_MOV[nome]
    G, rs = movimento_grupo(ini, fim)
    out = {}
    for it in ITENS:
        if it['n'] not in nomes: continue
        Ha, ra = H_ancora(it)
        tpl = render(it['en']); img, tx0, tx1 = tpl[0], tpl[1], tpl[2]
        if 'fim' in it:
            f = it['fim'][0]
            u, v, O, (smin, smax), (tmin, tmax) = init_banda(dict(it, banda=it['fim'][1:]), vermelho(f))
            p = O + u * smax + v * (tmin + tmax) / 2
            q = G[it['anc']] @ np.linalg.inv(G[f]) @ np.array([p[0], p[1], 1.0])
            xf = np.linalg.inv(Ha) @ q; xf = xf[0] / xf[2]
            k = (xf - tx0) / (tx1 - tx0)
            Sx = np.array([[k, 0, tx0 * (1 - k)], [0, 1, 0], [0, 0, 1.0]])
            Ha = Ha @ Sx
            KS[it['n']] = float(k)
            log('  %s: escala ao longo do texto ajustada por %.3f' % (it['n'], k))
        base = np.linalg.inv(G[it['anc']]) @ Ha
        res = {}
        for n in range(ini, fim + 1):
            Hn = G[n] @ base
            vis = visibilidade(img, tx0, tx1, vermelho(n), Hn)
            res[n] = (Hn, rs.get(n, 1.0), vis)
        out[it['n']] = res
        log('%s (%s): âncora r=%.2f, ECC médio do grupo %.2f' % (it['n'], nome, ra, np.mean(list(rs.values()))))
    return out


def estende(res, G, ini, fim, M_de=None):
    """completa quadros do grupo sem rastreio próprio usando o movimento do grupo"""
    if not res: return res
    a, b = min(res), max(res)
    for n in range(a - 1, ini - 1, -1):
        res[n] = (G[n] @ np.linalg.inv(G[n + 1]) @ res[n + 1][0], -2, None)
    for n in range(b + 1, fim + 1):
        res[n] = (G[n] @ np.linalg.inv(G[n - 1]) @ res[n - 1][0], -2, None)
    return res


def degenerado(Hm, tpl_wh):
    w, h = tpl_wh
    c = np.array([[0, 0, 1], [w, 0, 1], [w, h, 1], [0, h, 1]], float).T
    p = Hm @ c
    if np.any(p[2] <= 1e-6): return True
    p = p[:2] / p[2]
    area = 0.5 * abs(np.dot(p[0], np.roll(p[1], 1)) - np.dot(p[1], np.roll(p[0], 1)))
    lados = np.linalg.norm(p - np.roll(p, 1, 1), axis=0)
    return area < 50 or area > 4e7 or lados.max() / max(lados.min(), 1e-3) > 80

def saneia(res, G, anc, item, rmin=0.45):
    """troca quadros ruins/degenerados pelo movimento do grupo a partir do vizinho bom"""
    tpl = render(item['en']); img, tx0, tx1 = tpl[0], tpl[1], tpl[2]
    wh = (img.shape[1], img.shape[0])
    ns = sorted(res)
    for passo in (1, -1):
        n = anc + passo
        while n in res:
            Hn, r, vis = res[n]
            ruim = (r is not None and r < rmin) or degenerado(Hn, wh)
            if ruim and (n - passo) in res and n in G and (n - passo) in G:
                Hn = G[n] @ np.linalg.inv(G[n - passo]) @ res[n - passo][0]
                if degenerado(Hn, wh):
                    res[n] = (Hn, -3, np.zeros(24)); n += passo; continue
                res[n] = (Hn, -2, visibilidade(img, tx0, tx1, vermelho(n), Hn))
            elif vis is None:
                res[n] = (Hn, r, visibilidade(img, tx0, tx1, vermelho(n), Hn))
            n += passo
    return res


def seq_direto(ref, ini, fim):
    """G[n] (ref->n, afim) por ECC direto contra o quadro ref, com palpite por velocidade"""
    Mr = vermelho(ref)
    a = cv2.GaussianBlur(cv2.resize(Mr, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 1.5)
    G = {ref: np.eye(3)}; rs = {}
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 150, 1e-6)
    S = np.diag([0.5, 0.5, 1.0]); Si = np.linalg.inv(S)
    for passo, rng in ((1, range(ref + 1, fim + 1)), (-1, range(ref - 1, ini - 1, -1))):
        prev, prev2 = np.eye(3), None
        for n in rng:
            b = cv2.GaussianBlur(cv2.resize(vermelho(n), (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 1.5)
            pred = prev if prev2 is None else prev @ np.linalg.inv(prev2) @ prev
            melhor = (None, -1)
            for ini_ in (pred, prev):
                w0 = (S @ ini_ @ Si)[:2].astype(np.float32)
                try:
                    r, w = cv2.findTransformECC(a, b, w0, cv2.MOTION_AFFINE, crit, None, 1)
                except cv2.error:
                    continue
                if r > melhor[1]: melhor = (Si @ h3(w) @ S, float(r))
            if melhor[0] is None:
                melhor = (pred, -1)
            G[n], rs[n] = melhor
            prev2, prev = prev, melhor[0]
    return G, rs


def zoom_busca(ref, ini, fim, G0=None, regiao=None):
    """G[n] (ref->n) por busca de escala + translação (correlação), refinada por ECC.
    regiao: máscara (no quadro ref) do que seguir; nos outros quadros usa a região prevista"""
    Mr = vermelho(ref) if regiao is None else vermelho(ref) * regiao
    f = 4
    a = cv2.resize(Mr, (W // f, H // f), interpolation=cv2.INTER_AREA)
    G = {ref: np.eye(3) if G0 is None else G0}; rs = {}
    s_prev = 1.0 if G0 is None else np.sqrt(abs(np.linalg.det(G0[:2, :2])))
    vel = 1.0
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 150, 1e-6)
    Gant = G[ref]
    for n in range(ini, fim + 1):
        Mn = vermelho(n)
        if regiao is not None:
            Sg = np.array([[1.25, 0, 0], [0, 1.25, 0], [0, 0, 1]])
            rp = cv2.warpPerspective(regiao.astype(np.float32), Gant, (W, H)) > 0
            rp = cv2.dilate(rp.astype(np.uint8), np.ones((81, 81), np.uint8)) > 0
            Mn = Mn * rp
        b = cv2.resize(Mn, (W // f, H // f), interpolation=cv2.INTER_AREA)
        bb = cv2.GaussianBlur(b, (0, 0), 1.0)
        best = (-2, None, None)
        for s in s_prev * np.exp(np.linspace(np.log(0.97), np.log(1.35), 40)):
            # ref escalado por s (sobre a origem) e transladado: procura a translação
            A = np.array([[s, 0, 0], [0, s, 0]], np.float32)
            sz = (int(W / f * s) + 2, int(H / f * s) + 2)
            ws = cv2.warpAffine(a, A, sz)
            ws = cv2.GaussianBlur(ws, (0, 0), 1.0)
            # correlação normalizada: ws (grande) contra bb, todas as translações
            P = np.zeros((sz[1] + bb.shape[0], sz[0] + bb.shape[1]), np.float32)
            oy, ox = bb.shape[0] // 2, bb.shape[1] // 2
            P[oy:oy + sz[1], ox:ox + sz[0]] = ws
            if P.shape[0] < bb.shape[0] or P.shape[1] < bb.shape[1]: continue
            R = cv2.matchTemplate(P, bb, cv2.TM_CCORR_NORMED)
            _, mx, _, loc = cv2.minMaxLoc(R)
            if mx > best[0]:
                # ponto (0,0) do ref escalado fica em P em (ox,oy); bb começa em loc
                tx = (ox - loc[0]) * f; ty = (oy - loc[1]) * f
                best = (mx, s, (tx, ty))
        mx, s, (tx, ty) = best
        Gn = np.array([[s, 0, tx], [0, s, ty], [0, 0, 1.0]])
        # refino ECC (meia resolução)
        S = np.diag([0.5, 0.5, 1.0]); Si = np.linalg.inv(S)
        a2 = cv2.GaussianBlur(cv2.resize(Mr, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 1.5)
        b2 = cv2.GaussianBlur(cv2.resize(Mn, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 1.5)
        try:
            r, w = cv2.findTransformECC(a2, b2, (S @ Gn @ Si)[:2].astype(np.float32), cv2.MOTION_AFFINE, crit, None, 1)
            Gn2 = Si @ h3(w) @ S
            s2 = np.sqrt(abs(np.linalg.det(Gn2[:2, :2])))
            if abs(np.log(s2 / s)) < 0.15: Gn, mx = Gn2, r
        except cv2.error:
            pass
        G[n] = Gn; rs[n] = float(mx); s_prev = np.sqrt(abs(np.linalg.det(Gn[:2, :2]))); Gant = Gn
    return G, rs


def mede_estilo(item, H_anc, e, j):
    """cor do preenchimento (yuv) e perfil do brilho preto em função da distância
    (em unidades da fonte) medidos no quadro âncora"""
    import limpa as L
    tpl = render(item['en']); img = tpl[0]
    pe = cv2.warpPerspective((img > 0.2).astype(np.float32), H_anc, (W, H)) > 0
    pe = cv2.dilate(pe.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    ce = L.rgb(e)
    v, b, c = L._cores(ce)
    F = v & pe
    sc = np.sqrt(abs(np.linalg.det(H_anc[:2, :2]) / H_anc[2, 2] ** 2))
    core = cv2.erode(F.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    cor = np.median(e[:, core if core.sum() > 30 else F], axis=1)
    mE, mJ, rom = L.mascaras(e, j)
    d = cv2.distanceTransform((~F).astype(np.uint8), cv2.DIST_L2, 5)
    Ye = e[0].astype(float); Yj = j[0].astype(float)
    ok = (~mJ) & (Yj > 70) & (d > 0) & (d < 40 * max(sc, 0.3))
    prof = []
    for k in range(1, 30):
        r0, r1 = k - 0.5, k + 0.5   # em px de tela
        sel = ok & (d >= r0) & (d < r1)
        if sel.sum() < 20:
            prof.append(np.nan); continue
        a = 1 - np.median((Ye[sel] - 16) / (Yj[sel] - 16))
        prof.append(float(np.clip(a, 0, 1)))
    return dict(cor=[float(x) for x in cor], perfil=prof, escala=float(sc))
