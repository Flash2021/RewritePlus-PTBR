import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Dicas dos botões da janela de texto (mn_mw_hint00, 17 quadros): texto claro alinhado à direita. Traduzido do JP.
import numpy as np, caixa as K, folha
from PIL import Image
T = [('Return to last choice', 'Volta à escolha anterior'), ('Display backlog', 'Mostra o histórico de falas'),
     ('Replay voice', 'Repete a voz'), ('Toggle voice speed playback on/off', 'Liga/desliga a voz acelerada'),
     ('Toggle auto mode on/off', 'Liga/desliga o modo automático'), ('Message skip start/stop', 'Inicia/para o pulo de mensagens'),
     ('Toggle auto-skip function for read text on/off', 'Liga/desliga o pulo automático de texto já lido'),
     ('Close text window', 'Fecha a janela de texto'), ('Quicksave', 'Faz um salvamento rápido'), ('Quickload', 'Faz um carregamento rápido'),
     ('Open save screen', 'Abre a tela de salvar'), ('Open load screen', 'Abre a tela de carregar'), ('Return to title', 'Volta à tela de título'),
     ('Close game', 'Fecha o jogo'), ('Display achievements screen', 'Mostra a tela de conquistas'),
     ('Open config screen', 'Abre a tela de ajustes'), ('Share on Twitter', 'Abre a tela de postar no Twitter')]
rows = []; geo = None
for i, (r, q) in enumerate(K.quadros('mn_mw_hint00')):
    en, pt = T[i]; O = np.asarray(q.convert('RGBA')).astype(np.float32); Tm = np.zeros_like(O)
    aj = K.ajusta(q, Tm, en, 'dir', fontes=('segoe', 'segoesb', 'ss3', 'ss3sb'), tams=range(14, 22), sxs=(0.9, 0.95, 1.0, 1.05, 1.1), tracks=(0, 0.5, 1.0), geo=geo)
    if geo is None: geo = aj['geo']; EST = {k: aj[k] for k in ('cf', 'ch', 'r', 'g', 'k')}
    else: aj.update(EST)
    im, s2 = K.desenha(q, Tm, pt, aj, larg=q.width - 4)
    im.save(K.OUT + 'mn_mw_hint00__%d.png' % i); rows.append([q, K.img(aj['en']), im])
    print(i, aj['geo'], round(s2, 2), round(aj['err'], 1))
def f(x):
    b = Image.new('RGBA', x.size, (90, 90, 90, 255)); b.alpha_composite(x.convert('RGBA')); return b
folha.folha([[f(x) for x in r] for r in rows], (RAIZ + r'/imagens/zoom/mwh_pt.png'), esc=1)
