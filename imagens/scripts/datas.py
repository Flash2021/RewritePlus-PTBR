import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Datas bs_cl_aMMDD: "10/3 (Sun)" -> "3/10 (Sun)" (dia/mês do Brasil) com os próprios números do original.
# O dia da semana em inglês já vem assim no original japonês ("10月3日(Sun)"), então fica.
import sys, os, re
sys.path.insert(0, (RAIZ + r'/ferramentas')); import g00
import numpy as np
from PIL import Image
G = (RAIZ + '/backup/g00')
OUT = (RAIZ + r'/imagens/pt')
def segs(im):
    a = np.array(im)[:, :, 3]; col = (a > 0).any(0); S = []; s = None
    for x, v in enumerate(col):
        if v and s is None: s = x
        if not v and s is not None: S.append((s, x)); s = None
    if s is not None: S.append((s, len(col)))
    return S
res = {}
for n in sorted(os.listdir(G)):
    m = re.match(r'bs_cl_a1(\d)(\d\d)\.g00$', n)
    if not m: continue
    mes, dia = int('1' + m.group(1)), int(m.group(2))
    (reg, q), = g00.quadros(os.path.join(G, n))
    W, H = q.size
    S = segs(q)
    barra = [s for s in S if 105 <= s[0] <= 120][0]
    sem0 = 321 if q.getchannel('A').crop((300, 0, 321, H)).getbbox() is None and q.getchannel('A').crop((321, 0, W, H)).getbbox() and dia >= 10 else 285
    # bloco do dia da semana = da primeira coluna do "(" até o fim
    semana = [s for s in S if s[0] >= 280]
    sx = semana[0][0]
    dia_seg = [s for s in S if barra[1] < s[0] < sx]
    mes_blk = q.crop((0, 0, barra[0] - 10, H))      # "10"/"11" no lugar
    m_bb = mes_blk.getchannel('A').getbbox()
    d0, d1 = dia_seg[0][0], dia_seg[-1][1]
    dia_blk = q.crop((d0, 0, d1, H))
    sem_bb = q.crop((sx, 0, W, H)).getchannel('A').getbbox()
    sem_blk = q.crop((sx, 0, sx + sem_bb[2], H))
    novo = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fim_esq = m_bb[2]                                 # onde o mês terminava (93 ou 83)
    fim_esq = 93
    novo.alpha_composite(dia_blk, (fim_esq - (d1 - d0), 0))
    novo.alpha_composite(q.crop((barra[0], 0, barra[1], H)), (barra[0], 0))
    ini_dir = 173
    novo.alpha_composite(mes_blk.crop((m_bb[0], 0, m_bb[2], H)), (ini_dir, 0))
    fim_mes = ini_dir + m_bb[2] - m_bb[0]
    sw = sem_blk.width
    novo.alpha_composite(sem_blk, (321, 0)); assert 321 + sw <= W and 321 - fim_mes >= 50
    novo.save(os.path.join(OUT, n[:-4] + '.png'))
    res[n] = (mes, dia, fim_mes, 321)
print(len(res)); print(min(v[3]-v[2] for v in res.values()))
