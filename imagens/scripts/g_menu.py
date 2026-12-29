import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Rótulos de menu sobre fundo transparente: cada quadro (estado) calibrado à parte; quadros iguais reaproveitam.
import sys, os
sys.path.insert(0, (RAIZ + r'/ferramentas')); sys.path.insert(0, (RAIZ + r'/imagens'))
import g00, numpy as np, texto, folha, textos_img as T
from PIL import ImageChops
G = (RAIZ + '/backup/g00'); OUT = (RAIZ + r'/imagens/pt/')
def faz(n, textos, rows, fontes=('ss3', 'ss3sb', 'segoe', 'segoesb')):
    Q = g00.quadros(os.path.join(G, n + '.g00'))
    feitos = {}
    for i, (reg, q) in enumerate(Q):
        if q is None or textos[i] is None: continue
        en, pt = textos[i]
        chave = q.tobytes()
        if chave in feitos: img = feitos[chave]
        else:
            cal = texto.calibra(q, en, fontes=fontes, sxs=(0.85, 0.9, 0.95, 1.0), rs=(1, 1.5, 2), tracks=(-0.3, 0))
            est = texto.estilo(q, en, cal); est, err = texto.refina(q, en, est, 1)
            sx = est['sx']
            while True:
                img, w = texto.desenha(pt, est, q.size, sx=sx)
                bb = img.getchannel('A').getbbox()
                if bb[2] <= q.width or sx < 0.7: break
                sx -= 0.02
            feitos[chave] = img
            rows.append([q, texto.desenha(en, est, q.size)[0], img]); print(n, i, cal[1:5], round(err, 1), round(sx, 2), bb[2], q.width)
        img.save(OUT + '%s__%d.png' % (n, i))
if __name__ == '__main__':
    rows = []
    for n, (en, pt) in T.MENU.items():
        faz(n, [(en, pt)] * 5, rows)
    for n, lst in T.QUADROS.items():
        if n == 'mn_mw_cfm_label00': continue
        faz(n, lst, rows)
    for i in range(0, len(rows), 24):
        folha.folha(rows[i:i + 24], (RAIZ + r'/imagens/zoom/menu_%d.png') % (i // 24), esc=2)
