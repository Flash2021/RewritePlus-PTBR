import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# mapa: "Complete!" (vertical) -> "Completo!": gira, troca o último e pelo o da própria imagem, desgira
import sys, numpy as np
from PIL import Image
sys.path.insert(0, __file__.replace('\\', '/').rsplit('/', 1)[0])
import ui_base as U
a, b, d0 = [int(x) for x in sys.argv[1:4]] if len(sys.argv) > 3 else (87, 101, 18)
im = U.quadros('mp_si_comp00')[0][1].convert('RGBA').rotate(-90, expand=True)
O = np.asarray(im).astype(np.float32); R = O.copy()
R[:, a:b] = 0
P = O[:, d0:d0 + (b - a)]
def over(top, bot):
    ta = top[..., 3:] / 255; ba = bot[..., 3:] / 255; ao = ta + ba * (1 - ta)
    return np.concatenate([(top[..., :3] * ta + bot[..., :3] * ba * (1 - ta)) / np.maximum(ao, 1e-3), ao * 255], -1)
R[:, a:b] = over(P, R[:, a:b])
# junta as bordas: nas colunas vizinhas usa o máximo do contorno
out = Image.fromarray(np.clip(R, 0, 255).astype(np.uint8), 'RGBA').rotate(90, expand=True)
out.save(sys.argv[4] if len(sys.argv) > 4 else (RAIZ + r'/imagens/pt/mp_si_comp00__0.png'))
