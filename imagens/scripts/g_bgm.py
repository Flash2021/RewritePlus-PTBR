import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Músicas da galeria: mn_ex_mm_info_label_bgmNNN (texto branco com sombra, várias linhas)
import sys, os
sys.path.insert(0, (RAIZ + r'/ferramentas')); sys.path.insert(0, (RAIZ + r'/imagens'))
import g00, numpy as np, texto, linhas, folha, textos_img as T
G = (RAIZ + '/backup/g00'); OUT = (RAIZ + r'/imagens/pt/')
q0 = g00.quadros(os.path.join(G, 'mn_ex_mm_info_label_bgm001.g00'))[0][1]
cal = (0, 'ss3sb', 20, 0.8, 0, 18, -0.6, 0)
rows = []
for k in sorted(T.BGM):
    n = 'mn_ex_mm_info_label_bgm%03d' % k
    q = g00.quadros(os.path.join(G, n + '.g00'))[0][1]
    en = '\n'.join(T.BGM[k]); pt = '\n'.join(T.bgm_pt(k))
    est = texto.estilo(q, en, cal)
    est['cf'] = np.array([255, 255, 255], np.float32); est['co'] = est['cf']
    sx = 0.8
    while True:
        img, w = texto.desenha(pt, est, q.size, sx=sx)
        bb = img.getchannel('A').getbbox()
        if bb[2] <= q.width - 2 or sx < 0.7: break
        sx -= 0.02
    img.save(OUT + n + '.png')
    e1, _ = texto.desenha(en, est, q.size)
    rows.append([q, e1, img])
    print(n, round(texto.erro(q, e1), 1), sx)
for i in range(0, len(rows), 14):
    folha.folha(rows[i:i + 14], (RAIZ + r'/imagens/zoom/bgm_%d.png') % (i // 14), esc=1)
