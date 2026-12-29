import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Álbum de personagens: mn_mmb_item_fNNNN (branco com contorno cinza escuro e sombra)
import sys, os
sys.path.insert(0, (RAIZ + r'/ferramentas')); sys.path.insert(0, (RAIZ + r'/imagens'))
import g00, numpy as np, texto, linhas, folha, textos_img as T
G = (RAIZ + '/backup/g00'); OUT = (RAIZ + r'/imagens/pt/')
rows = []; REF = [None]
DIC, PRE, ARQ = (T.PISTAS, 'mn_mmd_item_', 'pistas') if 'pistas' in sys.argv else (T.MONSTROS, 'mn_mmc_item_', 'monstros') if 'monstros' in sys.argv else (T.NOMES, 'mn_mmb_item_', 'nomes')
for k, (en, pt) in sorted(DIC.items()):
    n = PRE + k
    q = g00.quadros(os.path.join(G, n + '.g00'))[0][1]
    FN = ('ss3',) if ARQ == 'monstros' else ('ss3b',); PS = (0.15,) if ARQ == 'monstros' else (0.4,); RS = (1,) if ARQ == 'monstros' else (1,)
    cal = texto.calibra(q, en, fontes=FN, tams=(17, 18, 19, 20), sxs=(0.86, 0.9, 0.94, 0.98, 1.02), rs=RS, tracks=(-0.5, 0) if ARQ == 'monstros' else (-0.5,), pesos=PS,
                        pitches=(14, 15, 16) if '\n' in en else (None,), tol=0.08)
    if cal is None: cal = (0, 'ss3b', 18, 0.9, 1, 15 if '\n' in en else None, -0.5, 0.4)
    est = texto.estilo(q, en, cal)
    est, err = texto.refina(q, en, est, 1)
    if ARQ == 'monstros':   # mesmo estilo em todos (o do primeiro), só a geometria muda
        if REF[0] is None: REF[0] = {kk: est[kk] for kk in ('cf', 'co', 'oa', 'g', 'sg', 'cg', 'gx', 'gy', 'gr', 'r', 'peso') if kk in est}
        else: est.update(REF[0])
    if '\n' in pt and '\n' not in en:   # PT em 2 linhas: entrelinha 15 e sobe meia linha
        est['pitch'] = 15; est['sx'] = max(est['sx'], 0.92); est['tam'] = max(est['tam'], 19); est['pos'] = (est['pos'][0], est['pos'][1] - 7); est['caixa'] = (est['caixa'][0], est['caixa'][1] - 7) + est['caixa'][2:]
    sx = est['sx']
    while True:
        img, w = texto.desenha(pt, est, q.size, sx=sx)
        bb = img.getchannel('A').getbbox()
        if (bb[2] <= q.width - 1 and bb[1] >= 0) or sx < 0.66: break
        sx -= 0.02
    if '\n' in pt:  # centraliza na vertical para não cortar acento nem sombra
        bb = img.getchannel('A').getbbox(); h = bb[3] - bb[1]; ny = (q.height - h) // 2
        from PIL import Image as _I
        novo = _I.new('RGBA', q.size, (0, 0, 0, 0)); novo.paste(img.crop((0, bb[1], q.width, bb[3])), (0, ny)); img = novo
        bb = img.getchannel('A').getbbox()
    img.save(OUT + n + '.png')
    e1, _ = texto.desenha(en, est, q.size) if '\n' not in pt or '\n' in en else (q, 0)
    rows.append([q, e1, img]); print(n, cal[2:6], round(err, 1), round(sx, 2), bb)
for i in range(0, len(rows), 20):
    folha.folha(rows[i:i + 20], (RAIZ + r'/imagens/zoom/%s_%d.png') % (ARQ, i // 20), esc=1)
