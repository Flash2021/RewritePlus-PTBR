import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# "Complete %" -> "Completo %": troca o último e pelo o da própria imagem (mesma fonte, mesma sombra)
import sys, numpy as np
from PIL import Image
sys.path.insert(0, __file__.replace('\\', '/').rsplit('/', 1)[0])
import ui_base as U
O = np.asarray(U.quadros('mn_ex_co_tap_bg00')[0][1].convert('RGBA')).astype(np.float32)
R = O.copy()
R[:31, 126:147] = 0                      # apaga o último "e" (acima do sublinhado só há transparência)
d = 109                                  # centro do o (≈27,5) -> centro do e (≈136,5)
R[:31, 19 + d:37 + d] = O[:31, 19:37]
Image.fromarray(np.clip(R, 0, 255).astype(np.uint8), 'RGBA').save((RAIZ + r'/imagens/pt/mn_ex_co_tap_bg00__0.png'))
