import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
import ui_base as U, ui_fit as F, numpy as np, folha
rows = []
def S_titulo(O):
    fill = (np.abs(O[..., :3] - (0, 37, 98)).max(-1) < 8) & (np.abs(O[..., 3] - 128) < 6)
    out = (O[..., 0] > 70) & (O[..., 3] > 170)
    return fill | out
for n, en in [('mn_tt_menu04', 'Gallery'), ('mn_tt_menu07', 'Resume'), ('mn_tt_menu05', 'Config')]:
    q = U.quadros(n)[0][1]; O = np.asarray(q.convert('RGBA')).astype(np.float32)
    S = S_titulo(O); Tm = np.zeros_like(O)
    p = F.geo_fit(S, en, ('georgiab',))
    p['co_max'] = True; p['co_pct'] = 97
    p = F.cores(O, Tm, en, p, grad=False)
    print(n, p['iou'], p['fn'], p['tam'], p['sx'], p['trk'], p['ro'], p['err'], flush=True)
    rows.append([q, F.img(F.camadas(Tm, p['Z_en'], p)), F.img(np.dstack([S * 255] * 3 + [np.full(S.shape, 255)]))])
folha.folha(rows, ((RAIZ + '/analise') + '/t1.png'), esc=4, fundo=(0, 0, 0, 255))
