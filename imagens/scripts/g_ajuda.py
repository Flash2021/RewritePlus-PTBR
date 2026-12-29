import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Ajuda do mapa (mp_help00): painel azul; título branco com sombra; corpo cinza com contorno branco (como o oficial)
import numpy as np, caixa as K, folha, texto
from PIL import Image
q = K.quadros('mp_help00')[0][1]; O = np.asarray(q.convert('RGBA')).astype(np.float32); H, W = O.shape[:2]
PAINEL = np.array([18, 105, 173, 128], np.float32)
R = O.copy()
for x0, y0, x1, y1 in ((70, 64, 300, 104), (76, 104, 186, 205), (186, 104, 620, 342)):
    R[y0:y1, x0:x1] = PAINEL
def poe(R, Z, x, y, cor, contorno=None, sombra=None):
    h, w = Z.shape; Zp = np.zeros((H, W), np.float32); Zp[y:y + h, x:x + w] = Z[:max(0, min(h, H - y)), :max(0, min(w, W - x))]
    def mix(A, c):
        A = A[..., None]; R[..., :3] = R[..., :3] * (1 - A) + np.array(c[:3]) * A; R[..., 3:] = R[..., 3:] * (1 - A) + 255 * A
    if sombra is not None:
        S = np.roll(np.roll(texto.borra(Zp, 1.0), 2, 0), 1, 1); mix(np.clip(S * 0.8, 0, 1), sombra)
    if contorno is not None:
        mix(np.clip(texto.dilata(Zp, 2) * 1.8, 0, 1), (255, 255, 255)); mix(np.clip(texto.dilata(Zp, 1) * 1.8, 0, 1), contorno)
    mix(Zp, cor)
def linha(t, fn, tam, sx):
    M, top = texto.mascara(t, fn, tam, sx, peso=0.2); return M, top
# calibração pelo inglês: altura/largura de "Change map display size" (188..?, linha 229)
def mede(t, fn, tam, sx):
    M, _ = linha(t, fn, tam, sx); ys, xs = np.where(M > 0.5); return xs.max() - xs.min() + 3, ys.max() - ys.min() + 3
Ten = (O[..., :3].mean(-1) > 150) & (O[..., 3] > 150)
def caixa_en(y0, y1, x0, x1):
    ys, xs = np.where(Ten[y0:y1, x0:x1]); return xs.max() - xs.min() + 1, ys.max() - ys.min() + 1, xs.min() + x0, ys.min() + y0
w_en, h_en, _, _ = caixa_en(229, 247, 185, 640)
best = None
for fn in ('ss3sb', 'ss3', 'segoesb'):
    for tam in range(13, 20):
        for sx in np.arange(0.7, 1.01, 0.02):
            w, h = mede('Change map display size', fn, tam, sx); e = abs(w - w_en) + 2 * abs(h - h_en)
            if best is None or e < best[0]: best = (e, fn, tam, sx)
_, FN, TAM, SX = best; print('corpo', best, w_en, h_en)
wt, ht, xt, yt = caixa_en(66, 100, 70, 300)
bt = None
for tam in range(22, 36):
    for sx in np.arange(0.8, 1.11, 0.02):
        w, h = mede('Controls', 'ss3', tam, sx); e = abs(w - wt) + 2 * abs(h - ht)
        if bt is None or e < bt[0]: bt = (e, tam, sx)
print('titulo', bt)
CINZA = (85, 85, 85)
def escreve(t, x, ytopo_en, larg=None, fn=FN, tam=TAM, sx=SX):
    s = sx
    while True:
        M, top = linha(t, fn, tam, s); ys, xs = np.where(M > 0.5)
        if larg is None or xs.max() - xs.min() + 3 <= larg or s < 0.6: break
        s -= 0.01
    # alinha o topo das maiúsculas: usa a altura de 'H' como referência
    MH, _ = linha('H', fn, tam, s); yH = np.where(MH.any(1) > 0)[0].min() if False else np.where((MH > 0.5).any(1))[0].min()
    poe(R, M, x - xs.min() + 1, ytopo_en - yH + 1, (255, 255, 255), contorno=CINZA)
    return s
# título
M, _ = linha('Controles', 'ss3', bt[1], bt[2]); ys, xs = np.where(M > 0.5); MH, _ = linha('C', 'ss3', bt[1], bt[2]); yC = np.where((MH > 0.5).any(1))[0].min()
poe(R, M, xt - xs.min(), yt - yC, (255, 255, 255), sombra=(8, 44, 73))
X0, X1, LARG = 82, 188, 612 - 188
ESQ = [(107, 'Mover mapa'), (144, 'Destino'), (162, 'Eventos')]
DIR = [(107, 'Arraste o mapa com o mouse, clique nas setas da tela ou use as'),
       (125, 'teclas direcionais (↑↓←→) para mover o mapa.'),
       (144, 'Clique nos ícones dos destinos para escolher aonde ir.'),
       (162, 'O mapa pode ter ícones semitransparentes. Passe o cursor sobre'),
       (180, 'eles para que apareçam e clique para iniciar um evento. Ícones'),
       (198, 'com cadeado ficam disponíveis ao cumprir certas condições.'),
       (229, 'Muda o tamanho do mapa exibido.'),
       (247, 'Ativa/desativa a inércia ao arrastar o mapa.'),
       (265, 'Mostra/oculta as setas da tela. Ocultas, não podem ser clicadas.'),
       (283, 'Define a direção da rolagem das teclas direcionais (↑↓←→).'),
       (301, 'Leva automaticamente ao próximo destino importante da história.'),
       (319, 'Define se, ao pular mensagens, o pulo continua ou para.')]
sxs = []
for y, t in ESQ: sxs.append(escreve(t, X0, y + 2, larg=186 - X0 - 4))
for y, t in DIR: sxs.append(escreve(t, X1, y + 2, larg=LARG))
print('sx', [round(float(s), 2) for s in sxs])
im = K.img(R); im.save(K.OUT + 'mp_help00.png')
def fundo(i):
    b = Image.new('RGBA', i.size, (128, 128, 128, 255)); b.alpha_composite(i.convert('RGBA')); return b
folha.folha([[fundo(q)], [fundo(im)]], (RAIZ + r'/imagens/zoom/ajuda.png'), esc=1)
