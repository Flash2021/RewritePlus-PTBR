import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# ef_ak_oppai_text00. JP: そして…銀河を目指す全てのおっぱいを愛する心へ、祝福を……。
# "Via Láctea" mantém o trocadilho de leite/peito do original (銀河 + おっぱい).
import numpy as np, caixa as K
from PIL import Image
EN = 'And so, to all the boob lovers, reach out into the Milky Way for your happiness...'
PT = 'E então... a todo coração que ama peitos e mira a Via Láctea, minha bênção......'
q = K.quadros('ef_ak_oppai_text00')[0][1]; Tm = np.zeros(np.asarray(q).shape[:2] + (4,), np.float32)
aj = K.ajusta(q, Tm, EN, 'centro', fontes=('ss3', 'ss3sb', 'segoe'), tams=range(34, 50), sxs=(0.85, 0.9, 0.95, 1.0), tracks=(-0.5, 0, 0.5))
print(aj['geo'], round(aj['err'], 1), aj['r'], aj['g'], aj['k'], aj['cf'], aj['ch'])
im, _ = K.desenha(q, Tm, PT, aj, larg=1200); im.save(K.OUT + 'ef_ak_oppai_text00.png'); print(im.getbbox())
def f(x):
    b = Image.new('RGBA', x.size, (60, 60, 90, 255)); b.alpha_composite(x.convert('RGBA')); return b.crop((0, 330, 1280, 420))
o = Image.new('RGB', (1280, 270)); o.paste(f(q), (0, 0)); o.paste(f(K.img(aj['en'])), (0, 90)); o.paste(f(im), (0, 180)); o.save((RAIZ + r'/imagens/zoom/opt_pt.png'))
