import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
import ui_base as U, texto, numpy as np, sys, folha
from PIL import Image
def recria(n, i, en, fontes, alvo=None, rs=(1, 1.5, 2), tracks=(-0.3, 0, 0.5)):
    q = U.quadros(n)[i][1]
    out = [q]
    for f in fontes:
        cal = texto.calibra(q, en, fontes=(f,), sxs=(0.8, 0.85, 0.9, 0.95, 1.0, 1.05, 1.1), rs=rs, tracks=tracks, tol=0.12)
        if not cal: continue
        est = texto.estilo(q, en, cal); est, err = texto.refina(q, en, est, 1)
        im = texto.desenha(en, est, q.size)[0]; out.append(im); print(n, f, round(cal[0], 3), cal[2:7], round(err, 1), flush=True)
    return out
if __name__ == '__main__':
    rows = []
    for n, i, en in [('mn_tt_menu04', 0, 'Gallery'), ('mn_tt_menu07', 0, 'Resume'), ('mn_mw_mw00c14', 0, 'Memory'), ('mn_ex_exit_pbtn00', 0, 'Exit')]:
        rows.append(recria(n, i, en, ('bonumb', 'cambriab', 'georgiab', 'timesb', 'scholab')))
    folha.folha(rows, ((RAIZ + '/analise') + '/recria.png'), esc=3, fundo=(0, 0, 0, 255))
