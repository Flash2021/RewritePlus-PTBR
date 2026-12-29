import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Ajuda das telas de salvar (mn_sva_help00-02) e carregar (mn_svb_help00-02). Traduzido do japonês.
# Caixas lisas: limpa o miolo com a cor mais comum e escreve à esquerda, mesma margem e passo de linha do inglês.
import numpy as np, caixa as K, folha, texto
from PIL import Image
CAIXAS = {'pag': (982, 97, 1219, 183), 'dado': (669, 173, 861, 203), 'sel': (140, 228, 747, 334), 'tranca': (876, 271, 1222, 323),
          'coment': (707, 348, 1099, 412), 'ajuda': (989, 444, 1151, 474), 'lixo': (748, 514, 1120, 544)}
COMUM = {'pag': ['Muda a página.', '1~20 - Dados salvos normais', 'A - Salvamentos automáticos', 'Q - Salvamentos rápidos'],
         'sel': ['Cada clique seleciona/desmarca os dados salvos.', 'Dá para trocar os dados de lugar ou apagá-los na lixeira.',
                 'Clicando em Copiar, os dados selecionados viram a origem', 'da cópia; depois, escolha o destino para copiá-los.',
                 '(Também dá para trocar, copiar e apagar arrastando)'],
         'tranca': ['Tranca os dados para impedir que sejam', 'sobrescritos, copiados por cima ou apagados.'],
         'coment': ['Clique para escrever um comentário.', 'Depois de digitar, aperte Enter ou clique na tela', 'para guardar o comentário.'],
         'ajuda': ['Mostra a ajuda.'], 'lixo': ['Lixeira. Apaga os dados salvos selecionados.']}
NOVO = {0: (479, 518, [(None, ['Dados salvos recém-criados.'])]),
        1: (459, 548, [(472, ['Dados recém-criados pelo salvamento automático.']),
                       (502, ['Área do próximo salvamento automático.', 'Os dados que estiverem nela serão sobrescritos.'])]),
        2: (439, 548, [(456, ['Dados recém-criados pelo salvamento rápido.', 'São estes que o "Carregar rápido" carrega.']),
                       (502, ['Área do próximo salvamento rápido.', 'Os dados que estiverem nela serão sobrescritos.'])])}
EST = {'sva': dict(cf=np.array([187., 52, 68]), ch=np.array([255., 255, 255]), r=2),
       'svb': dict(cf=np.array([255., 255, 255]), ch=np.array([43., 78, 129]), r=1)}
PITCH = 18
def plano(R, x0, y0, x1, y1):
    seg = R[y0:y1, x0:x1].reshape(-1, 4).astype(np.int32); u, c = np.unique(seg, axis=0, return_counts=True); R[y0:y1, x0:x1] = u[c.argmax()]
def calibra(O):
    t = (O[..., :3].min(-1) > 240) & (O[..., 3] > 240)
    ys, xs = np.where(t[237:250, 150:740]); w = xs.max() - xs.min() + 1
    # altura do "C" inicial (com contorno) para o tamanho
    cc = t[230:255, 150:168]; yc = np.where(cc.any(1))[0]; hC = yc.max() - yc.min() + 1
    best = None
    for fn in ('ss3b', 'segoeb', 'ss3sb'):
        for tam in range(11, 19):
            MC, _ = texto.mascara('C', fn, tam); D = texto.dilata(MC, 2) > 0.3; my = np.where(D.any(1))[0]; h = my.max() - my.min() + 1
            for sx in np.arange(0.8, 1.11, 0.02):
                M, _ = texto.mascara('Clicking selects/deselects the save data,', fn, tam, sx); D = texto.dilata(M, 2) > 0.3; mx = np.where(D.any(0))[0]
                e = abs(mx.max() - mx.min() + 1 - w) + 4 * abs(h - hC)
                if best is None or e < best[0]: best = (e, fn, tam, sx)
    print('  calib', best, w, hC)
    return best[1:]
def linha_top(O, x0, y0, x1, y1):
    t = (O[y0:y1, x0 + 3:x1 - 3, :3].min(-1) > 240) & (O[y0:y1, x0 + 3:x1 - 3, 3] > 240)
    ys, xs = np.where(t); return y0 + ys.min(), x0 + 3 + xs.min()
def escreve(R, linhas, x, ytop, geo, est, xmax):
    fn, tam, sx = geo; MH, _ = texto.mascara('H', fn, tam, sx); yH = np.where((MH > 0.5).any(1))[0].min()
    for j, t in enumerate(linhas):
        if not t: continue
        s = sx
        while True:
            M, _ = texto.mascara(t, fn, tam, s); xs = np.where((M > 0.3).any(0))[0]
            if x + xs.max() - xs.min() + est['r'] + 2 <= xmax or s < 0.7: break
            s -= 0.01
        if s < sx - 0.001: print('   aperto', round(float(s), 2), t)
        H, W = R.shape[:2]
        Z = K.no_quadro(M, H, W, x + est['r'] - xs.min(), ytop + j * PITCH + est['r'] + 1 - yH)
        R[:] = K.compoe(R, Z, est['cf'], est['ch'], est['r'], 0.4, 3)
import cv2
SELO = [np.asarray(Image.open(K.OUT + 'mn_svc_sb_new00__%d.png' % k).convert('RGBA')).astype(np.float32) for k in (0, 1)]   # novo! / próximo (já traduzidos)
SELO_EN = [np.asarray(q.convert('RGBA')).astype(np.float32) for r, q in K.quadros('mn_svc_sb_new00')[:2]]
def troca_selos(O, R):
    """Selos new!/next da ajuda -> novo!/próximo: acha o selo inglês, apaga (cor lisa da caixa) e põe o PT, apertado na largura até os 'ooo'."""
    Hp = O[..., :3] * O[..., 3:] / 255
    for k in (0, 1):
        T = SELO_EN[k]; m = T[..., 3] > 128
        r = cv2.matchTemplate(Hp[380:600, :220].astype(np.float32), (T[..., :3] * T[..., 3:] / 255).astype(np.float32), cv2.TM_SQDIFF, mask=np.repeat(m[..., None], 3, 2).astype(np.float32))
        mn, _, (x, y), _ = cv2.minMaxLoc(r); y += 380
        if mn / m.sum() / 3 > 60: continue
        h, w = m.shape
        pinta = texto.dilata((T[..., 3] > 8).astype(np.float32), 2) > 0.2
        anel = texto.dilata(pinta.astype(np.float32), 2) > 0.2
        viz = O[y:y + h, x:x + w][anel & ~pinta].astype(np.int32); u, c = np.unique(viz, axis=0, return_counts=True); cor = u[c.argmax()]
        reg = R[y:y + h, x:x + w]; reg[pinta] = cor
        # espaço até os 'ooo' (primeiro branco à direita do selo na faixa dele)
        xs_en = np.where((T[..., 3] > 8).any(0))[0]; x_ini = x + xs_en.min()
        faixa = (O[y:y + h, x + xs_en.max() - 10:x + 160, :3].min(-1) > 220) & (O[y:y + h, x + xs_en.max() - 10:x + 160, 3] > 200)
        x_dots = x + xs_en.max() - 10 + np.where(faixa.any(0))[0].min()
        P = SELO[k]; xs = np.where((P[..., 3] > 8).any(0))[0]; P = P[:, xs.min():xs.max() + 1]
        larg = x_dots - 4 - x_ini
        if P.shape[1] > larg: P = np.asarray(Image.fromarray(np.clip(P, 0, 255).astype(np.uint8), 'RGBA').resize((larg, h), Image.LANCZOS)).astype(np.float32)
        print('   selo', k, 'em', (x, y), 'larg', P.shape[1], 'dots', x_dots)
        a = P[..., 3:] / 255; dst = R[y:y + h, x_ini:x_ini + P.shape[1]]; ad = dst[..., 3:] / 255; ao = a + ad * (1 - a)
        dst[..., :3] = (P[..., :3] * a + dst[..., :3] * ad * (1 - a)) / np.maximum(ao, 1e-3); dst[..., 3:] = ao * 255
rows = []
for tipo in ('sva', 'svb'):
    for i in range(3):
        n = 'mn_%s_help%02d' % (tipo, i); q = K.quadros(n)[0][1]; O = np.asarray(q.convert('RGBA')).astype(np.float32); R = O.copy()
        geo = calibra(O); est = EST[tipo]; print(n, geo)
        txt = dict(COMUM); txt['dado'] = ['Salva os dados.'] if tipo == 'sva' else ['Carrega os dados.']
        for k, (x0, y0, x1, y1) in CAIXAS.items():
            yt, xt = linha_top(O, x0, y0, x1, y1); plano(R, x0 + 1, y0 + 1, x1 - 1, y1 - 1)
            escreve(R, txt[k], xt, yt, geo, est, x1 - 6)
        y0, y1, grupos = NOVO[i]
        yt, _ = linha_top(O, 172, y0, 592, y1); plano(R, 167, y0 + 1, 591, y1 - 1)  # 167: os 'ooo' vão até 165; o fantasma japonês do svb_help00 começa em 166
        for (yg, ls) in grupos: escreve(R, ls, 178, yg or yt, geo, est, 586)
        troca_selos(O, R)
        if n == 'mn_svb_help00':   # o fantasma japonês passa por baixo dos 'ooo': na faixa deles fica só o ponto (branco + contorno), o resto vira a cor lisa da caixa
            reg = R[481:517, 136:172]; Og = O[481:517, 136:172]
            pt_ = texto.dilata(((Og[..., :3].min(-1) > 200) & (Og[..., 3] > 200)).astype(np.float32), 1) > 0.2
            seg = R[481:517, 300:580].reshape(-1, 4).astype(np.int32); u, c = np.unique(seg, axis=0, return_counts=True)
            reg[~pt_] = u[c.argmax()]
        im = K.img(R); im.save(K.OUT + n + '.png')
        def fundo(x):
            b = Image.new('RGBA', x.size, (128, 128, 128, 255)); b.alpha_composite(x.convert('RGBA')); return b
        rows.append([fundo(im)])
for j, r in enumerate(rows): r[0].save((RAIZ + r'/imagens/zoom/sv_pt_%d.png') % j)
