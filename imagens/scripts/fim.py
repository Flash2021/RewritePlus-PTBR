# "Fin" -> "Fim": o m é feito do próprio n da imagem (o trecho perna+arco é repetido), F e i originais
import sys, numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('\\', 1)[0].rsplit('/', 1)[0])
import ui_base as U
O = np.asarray(U.quadros('ef_ev_ofin_fin00')[0][1].convert('RGBA')).astype(np.float32)
H, W = O.shape[:2]
corte, ini, d = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else None
A = O[..., 3].copy()
B = np.zeros_like(A)
B[:, :corte] = A[:, :corte]                      # F, i e a 1ª perna + começo do arco
seg = A[:, ini:]                                # da 1ª perna do n até o fim (arco + 2ª perna com rabicho)
x0 = corte - (corte - ini) + (corte - ini)      # cola o segmento a partir do corte
sh = corte - ini if d is None else d
C = np.zeros_like(A); w = min(W - ini - 0, W - (ini + sh)); C[:, ini + sh: ini + sh + w] = A[:, ini: ini + w]
m = np.maximum(B, C)
# junção suave: no trecho ao redor do corte usa o máximo das duas
R = np.zeros_like(O); R[..., :3] = 255; R[..., 3] = m
# centraliza
xs = np.where((m > 5).any(0))[0]; xs0 = np.where((A > 5).any(0))[0]
cx_o = (xs0.min() + xs0.max()) / 2; cx_n = (xs.min() + xs.max()) / 2; s = int(round(cx_o - cx_n))
R2 = np.zeros_like(R); R2[..., :3] = 255
if s < 0: R2[:, :W + s] = R[:, -s:]
else: R2[:, s:] = R[:, :W - s]
print('bbox novo', xs.min(), xs.max(), 'desloc', s, 'largura', W)
Image.fromarray(np.clip(R2, 0, 255).astype(np.uint8), 'RGBA').save(sys.argv[4] if len(sys.argv) > 4 else 'fim.png')
