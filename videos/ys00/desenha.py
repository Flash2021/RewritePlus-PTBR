"""ys00: desenha o português (frases vermelhas + linha de tradução do karaokê) sobre o quadro limpo.
Trabalha em yuv444 (3,H,W) uint8, no mesmo espaço de cor da decodificação usada nas medições."""
import os, pickle, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import frases as F

AQUI = F.AQUI; VID = F.VID
RASTREIO = os.path.join(VID, 'analise', 'ys00_rastreio.pkl')
W, H = 1280, 720

# --- estilo medido (analise/ys00_estilo.json): preenchimento vermelho puro, brilho preto opaco de ~12 px
COR_VERM = (76, 85, 255)
RAIO_BRILHO = 12

# --- karaokê: Comic Sans MS do Windows (só desenhada no vídeo; o arquivo da fonte NUNCA é distribuído)
FONTE_KAR = r'C:\Windows\Fonts\comic.ttf'
TAM_KAR = 57.38
CONTORNO_KAR = 2
BASE_KAR = 670
LARG_MAX_KAR = 1230
KARAOKE = [
    (350, 457, "Oh, Yoshino"),
    (464, 687, "Todo mundo é grato a você"),
    (805, 1029, "Não dá pra explicar direito o porquê,"),
    (1035, 1259, "mas, enfim, somos muito gratos a você"),
    (1262, 1488, "Yoshino! Yoshino! Ah, Yoshino!"),
    (1493, 1835, "Oh, o Yoshino sempre vai ser o número um!"),
    (1949, 2060, "Oh, Yoshino"),
    (2064, 2287, "Todo mundo é grato a você"),
    (2406, 2629, "Parece que nem tem muito o que agradecer,"),
    (2634, 2749, "mas só de você estar neste mundo,"),
    (2750, 2860, "já é o bastante"),
    (2863, 3088, "Yoshino! Yoshino! Ah, Yoshino!"),
    (3092, 3427, "Oh, o Yoshino sempre vai ser o melhor!"),
    (3435, 3656, "Obrigado! Ultra Yoshino!"),
    (3663, 3889, "Hiper Yoshino!"),
]

_R = None
def rastreio():
    global _R
    if _R is None:
        _R = pickle.load(open(RASTREIO, 'rb'))
    return _R


def _disco(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


# ---------------------------------------------------------------- frases vermelhas
def _camadas():
    """lista de camadas: (nome_item_que_dá_o_movimento, img_pt, T (pt->fonte EN), px0, px1)"""
    R = rastreio()
    it = {i['n']: i for i in F.ITENS}
    cam = []
    for i in F.ITENS:
        if 'pt' not in i:
            continue
        en = F.render(i['en']); pt = F.render(i['pt'])
        if i.get('escala_lider'):
            # palavra curta (ex.: "I"): a escala própria não é confiável; usa a do líder,
            # centrada onde está a linha EN no quadro âncora
            anc = i['anc']; Hl = R[i['lider']][anc][0]; Ho = R[i['n']][anc][0]
            c = Ho @ np.array([(en[1] + en[2]) / 2, (en[4] + en[5]) / 2, 1.])
            q = np.linalg.inv(Hl) @ c; q = q[:2] / q[2]
            T = np.array([[1, 0, q[0] - (pt[1] + pt[2]) / 2], [0, 1, q[1] - (pt[4] + pt[5]) / 2], [0, 0, 1.]])
            cam.append((i['lider'], pt[0], T, pt[1], pt[2]))
            continue
        tx0, tx1 = en[1], en[2]; px0, px1 = pt[1], pt[2]
        we, wp = tx1 - tx0, px1 - px0
        sx = min(1.0, max(1.25 * we, we + 60) / wp)
        print('  %s: largura PT/EN %.2f -> x %.2f' % (i['n'], wp / we, sx)) if os.environ.get('YS_LOG') else None
        if i.get('encolhe') and wp > we:
            # cabe na largura do inglês diminuindo por igual (base da letra fica no lugar)
            s = 0.92 * we / wp; yb = en[3]
            T = np.array([[s, 0, tx0 - s * px0], [0, s, yb * (1 - s)], [0, 0, 1.]])
        elif i.get('al') == 'c':
            T = np.array([[sx, 0, (tx0 + tx1) / 2 - sx * (px0 + px1) / 2], [0, 1, 0], [0, 0, 1.]])
        else:
            T = np.array([[sx, 0, tx0 - sx * px0], [0, 1, 0], [0, 0, 1.]])
        cam.append((i['n'], pt[0], T, px0, px1))
    # grupos: palavra PT k numa posição interpolada entre as linhas EN do grupo (no quadro âncora)
    for g, palavras in F.GRUPOS.items():
        linhas = [i for i in F.ITENS if i.get('grupo') == g]
        m, k = len(linhas), len(palavras)
        anc = linhas[0]['anc']
        cent = []
        for l in linhas:
            en = F.render(l['en'])
            p = np.array([(en[1] + en[2]) / 2, (en[4] + en[5]) / 2, 1.])
            q = R[l['n']][anc][0] @ p
            cent.append(q[:2] / q[2])
        for w, pal in enumerate(palavras):
            t = w * (m - 1) / max(k - 1, 1)
            a = int(np.floor(t)); b = min(a + 1, m - 1); f = t - a
            c = (1 - f) * cent[a] + f * cent[b]
            la = linhas[a]
            q = np.linalg.inv(R[la['n']][anc][0]) @ np.array([c[0], c[1], 1.])
            q = q[:2] / q[2]
            pt = F.render(pal)
            T = np.array([[1, 0, q[0] - (pt[1] + pt[2]) / 2], [0, 1, q[1] - (pt[4] + pt[5]) / 2], [0, 0, 1.]])
            cam.append((la['n'], pt[0], T, pt[1], pt[2]))
    return cam

_CAM = None
def camadas():
    global _CAM
    if _CAM is None:
        _CAM = _camadas()
    return _CAM


_ALFA = {}
def alfa(nome, n, borda=10):
    """opacidade da linha no quadro n: 1 no meio do trecho; perto das pontas segue a cobertura
    de vermelho (pega entradas/saídas em fade). Partes fora da tela (NaN) não contam."""
    if nome not in _ALFA:
        r = rastreio()[nome]
        cob = {}
        for k, (Hk, rk, vk) in r.items():
            v = np.asarray(vk, float) if vk is not None else np.array([np.nan])
            cob[k] = np.nanmedian(v) if np.any(~np.isnan(v)) else np.nan
        vals = np.array([x for x in cob.values() if not np.isnan(x)])
        ref = np.median(vals) if len(vals) else 1.0
        _ALFA[nome] = (cob, max(ref, 1e-3), min(r), max(r))
    cob, ref, a, b = _ALFA[nome]
    if a + borda <= n <= b - borda:
        return 1.0
    c = cob.get(n, np.nan)
    if np.isnan(c):
        return 1.0
    return float(np.clip(c / ref / 0.6, 0, 1))


def frases(n, q):
    """aplica as frases PT no quadro q (yuv444 uint8) do quadro n; devolve novo array"""
    R = rastreio()
    out = None
    for nome, img, T, px0, px1 in camadas():
        r = R.get(nome)
        if r is None or n not in r:
            continue
        Hn, rr, vis = r[n]
        if rr is not None and rr == -3:
            continue
        Ht = Hn @ T
        h, w = img.shape
        al = alfa(nome, n)
        if al <= 0.01:
            continue
        A = img * al
        # caixa na tela
        c = np.array([[0, 0, 1], [w, 0, 1], [w, h, 1], [0, h, 1]], float).T
        p = Ht @ c
        if np.any(p[2] <= 1e-6):
            continue
        p = p[:2] / p[2]
        x0 = int(max(0, np.floor(p[0].min()) - RAIO_BRILHO - 2)); x1 = int(min(W, np.ceil(p[0].max()) + RAIO_BRILHO + 2))
        y0 = int(max(0, np.floor(p[1].min()) - RAIO_BRILHO - 2)); y1 = int(min(H, np.ceil(p[1].max()) + RAIO_BRILHO + 2))
        if x1 <= x0 or y1 <= y0:
            continue
        Sh = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]])
        fill = cv2.warpPerspective(A, Sh @ Ht, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
        if fill.max() < 0.02:
            continue
        glow = cv2.dilate(fill, _disco(RAIO_BRILHO))
        if out is None:
            out = q.astype(np.float32)
        reg = out[:, y0:y1, x0:x1]
        reg[0] *= (1 - glow)
        reg[1] = reg[1] * (1 - glow) + 128 * glow
        reg[2] = reg[2] * (1 - glow) + 128 * glow
        for ch in range(3):
            reg[ch] = reg[ch] * (1 - fill) + COR_VERM[ch] * fill
    if out is None:
        return q
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- karaokê
_KM = {}
def _mascaras_kar(txt):
    if txt in _KM:
        return _KM[txt]
    t = TAM_KAR
    while True:
        f = ImageFont.truetype(FONTE_KAR, t)
        bb = f.getbbox(txt, anchor='ms', stroke_width=CONTORNO_KAR)
        if bb[2] - bb[0] <= LARG_MAX_KAR or t < 30:
            break
        t *= 0.98
    o = Image.new('L', (W, H)); fi = Image.new('L', (W, H))
    ImageDraw.Draw(o).text((W / 2, BASE_KAR), txt, font=f, fill=255, anchor='ms',
                           stroke_width=CONTORNO_KAR, stroke_fill=255)
    ImageDraw.Draw(fi).text((W / 2, BASE_KAR), txt, font=f, fill=255, anchor='ms')
    O = np.asarray(o, np.float32) / 255; Fm = np.asarray(fi, np.float32) / 255
    ys, xs = np.where(O > 0)
    caixa = (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1)
    _KM[txt] = (O, Fm, caixa)
    return _KM[txt]


def karaoke(n, q):
    for a, b, txt in KARAOKE:
        if a <= n <= b:
            O, Fm, (y0, y1, x0, x1) = _mascaras_kar(txt)
            out = q.copy()
            reg = out[:, y0:y1, x0:x1].astype(np.float32)
            o = O[y0:y1, x0:x1]; f = Fm[y0:y1, x0:x1]
            reg[0] = reg[0] * (1 - o)
            reg[0] = reg[0] * (1 - f) + 254 * f
            reg[1] = reg[1] * (1 - o) + 128 * o
            reg[2] = reg[2] * (1 - o) + 128 * o
            out[:, y0:y1, x0:x1] = np.clip(reg + 0.5, 0, 255).astype(np.uint8)
            return out
    return q


def quadro(n, limpo):
    return karaoke(n, frases(n, limpo))
