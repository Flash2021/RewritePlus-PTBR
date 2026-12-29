import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Quantas fatias de 33 px o roteiro mostra em cada frase dos prólogos (sys50_ef00_ev10 / ev11).
# O roteiro inglês mostra só as fatias da frase inglesa; a frase em PT pode ser mais comprida.
# Mede as imagens em PT (imagens/pt) e grava ferramentas/fatias_prologo.json, usado por grava.py.
import sys, json, os
import numpy as np
from PIL import Image
B = RAIZ
sys.path.insert(0, B + '/ferramentas')
import siglus
from grava import acha_fatias
PT = B + '/imagens/pt/'
d, P, nomes, cenas = siglus.le_pck()
out = {}
for cena, imgs, S in (('sys50_ef00_ev10', ('ef_ev_pra_moji00', 'ef_ev_pra_moji01'), 32),
                      ('sys50_ef00_ev11', ('ef_ev_prc_moji00',), 37)):
    s = cenas[nomes.index(cena)]
    en = [c for _, _, c in acha_fatias(s)]
    novo = []
    for k, c in enumerate(en):
        ult = -1
        for n in imgs:
            for i in range(S):
                a = np.asarray(Image.open(PT + '%s__%d.png' % (n, k * S + i)).convert('RGBA'))[..., 3]
                if (a > 8).any():
                    ult = max(ult, i)
        novo.append(min(S, ult + 1) if ult >= 0 else c)
    out[cena] = novo
    print(cena, 'mudadas', sum(1 for a, b in zip(en, novo) if a != b), 'de', len(en))
    for k, (a, b) in enumerate(zip(en, novo)):
        if a != b:
            print('  frase %d: %d -> %d fatias' % (k, a, b))
json.dump(out, open(B + '/ferramentas/fatias_prologo.json', 'w'), indent=1)
