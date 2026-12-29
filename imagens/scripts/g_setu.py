import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Explicação do mapa (mp_setu01, 2 quadros, 3 linhas centradas): branco com contorno azul.
# Quadro 1 segue o japonês: ícones do cadeado e do "!" (a versão inglesa tirou) antes do texto.
import sys, numpy as np, caixa as K, folha, texto
CF = np.array([255., 255, 255]); CH = np.array([87., 157, 255])
sys.path.insert(0, (RAIZ + '/ferramentas')); import g00
from PIL import Image
J = g00.quadros((JP_DIR + '/g00/mp_setu01.g00'))
TX = {0: [("Dragging the map on the phone screen will move it around.", "Arraste o mapa na tela do celular para movê-lo.", None),
          ("Click on the icon in the destination.", "Coloque o cursor no ícone do destino e clique.", None),
          ("(more detailed instructions can be found by pressing the HELP button on the phone's screen)", "(Para ver os controles em detalhes, consulte o HELP na tela do celular)", None)],
      1: [("Icons might appear whenever your mouse passes over certain areas of the map.", "pode ser escolhido quando certas condições forem cumpridas.", (362, 35, 25)),
          ("Clicking on the spot where the icon is will trigger a mini-event.", "permite escolher um minievento quando o cursor passa por cima.", (242, 70, 23)),
          ("(not seeing the mini-event will have no effect on the story)", "(Não ver os minieventos não atrapalha o andamento da história)", None)]}
def icone(i, cx, cy, r):
    O = np.asarray(J[i][1].convert('RGBA')).astype(np.float32)
    c = O[cy - r:cy + r + 1, cx - r:cx + r + 1].copy(); yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    c[..., 3] *= np.clip(r + 0.5 - np.hypot(xx, yy), 0, 1); return c
rows = []
for i, (rr, q) in enumerate(K.quadros('mp_setu01')):
    O = np.asarray(q.convert('RGBA')).astype(np.float32); H, W = O.shape[:2]
    a = (O[..., 3] > 40).any(1); bordas = [y for y in range(1, H) if a[y] != a[y - 1]]
    faixas = list(zip(bordas[0::2], bordas[1::2]))
    R = np.zeros_like(O); EN = np.zeros_like(O); ICS = []
    for (en, pt, ic), (y0, y1) in zip(TX[i], faixas):
        y0 -= 2; y1 += 2
        b = q.crop((0, y0, W, y1)); Tm = np.zeros((y1 - y0, W, 4), np.float32)
        Ob = O[y0:y1]; m = Ob[..., 3] > 40; ys, xs = np.where(m); bx0, bx1, by0, by1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        best = None
        for fn in ('ss3b', 'segoeb'):
            for tam in range(16, 36):
                for sx in np.arange(0.8, 1.06, 0.025):
                    M, _ = texto.mascara(en, fn, tam, sx); D = texto.dilata(M, 2) > 0.3; my, mx = np.where(D)
                    e = abs((mx.max() - mx.min() + 1) - (bx1 - bx0)) + 3 * abs((my.max() - my.min() + 1) - (by1 - by0))
                    if best is None or e < best[0]: best = (e, fn, tam, sx, my.min(), mx.min())
        e, fn, tam, sx, mtop, mleft = best
        oy = by0 - mtop; hb = y1 - y0
        def render(t, x_left, s):
            M, _ = texto.mascara(t, fn, tam, s); return K.no_quadro(M, hb, W, x_left, oy), M
        Zen, _ = render(en, bx0 - mleft, sx); EN[y0:y1] = np.maximum(EN[y0:y1], K.compoe(Tm, Zen, CF, CH, 2, 0.6, 3))
        s2 = sx
        while True:
            M, _ = texto.mascara(pt, fn, tam, s2); xs2 = np.where((M > 0.3).any(0))[0]; tw = xs2.max() - xs2.min() + 5
            extra = 0 if ic is None else 2 * ic[2] + 1 + 8
            if tw + extra <= W - 30 or s2 < 0.7: break
            s2 -= 0.01
        dx = int(round(W / 2 - (tw - 4) / 2)) - xs2.min(); dy = oy
        print(i, fn, tam, round(float(sx), 3), round(float(s2), 3), e)
        if ic is not None:
            I = icone(1, *ic); iw = I.shape[1]; gap = 8
            xs = np.where((M > 0.4).any(0))[0]; tw = xs.max() - xs.min() + 1; tot = iw + gap + tw
            x0 = int(round(W / 2 - tot / 2)); dx = x0 + iw + gap - xs.min()
        Z = K.no_quadro(M, hb, W, dx, dy)
        Rb = K.compoe(Tm, Z, CF, CH, 2, 0.6, 3)
        if ic is not None: ICS.append((I, x0, ic))
        R[y0:y1] = np.where(Rb[..., 3:] > R[y0:y1][..., 3:], Rb, R[y0:y1])
    for I, x0, (cx, cy, r) in ICS:
        al = I[..., 3:] / 255; seg = R[cy - r:cy + r + 1, x0:x0 + I.shape[1]]
        seg[..., :3] = seg[..., :3] * (1 - al) + I[..., :3] * al; seg[..., 3:] = seg[..., 3:] * (1 - al) + 255 * al
    im = K.img(R); im.save(K.OUT + 'mp_setu01__%d.png' % i)
    def fundo(x):
        bb = Image.new('RGBA', x.size, (128, 128, 128, 255)); bb.alpha_composite(x.convert('RGBA')); return bb
    rows += [[fundo(q)], [fundo(K.img(EN))], [fundo(im)]]
folha.folha(rows, (RAIZ + r'/imagens/zoom/setu.png'), esc=1)
