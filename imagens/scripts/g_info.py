import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Linhas de ajuda do save/load: mn_sva_info00 (azul) e mn_svb_info00 (vermelho), 6 quadros 610x19, fundo transparente
import sys, os
sys.path.insert(0, (RAIZ + r'/ferramentas'))
import g00, numpy as np, texto, folha
from PIL import Image
G = (RAIZ + '/backup/g00'); OUT = (RAIZ + r'/imagens/pt/')
EN = ['Normal save data - Freely modifiable',
      'Autosave history - Save data will be created automatically when the in-game date changes',
      'Quicksave history - Pressing Quicksave will create a save file here',
      'Exchange - Exchange save data between two save file slots',
      'Copy - Copy first save file selected to second selected save slot',
      'Delete - Delete selected save data']
PT = ['Saves normais - Podem ser alterados livremente',
      'Histórico de salvamento automático - Um save é criado sempre que a data do jogo muda',
      'Histórico de salvamento rápido - Usar o salvamento rápido cria um save aqui',
      'Trocar - Troca os saves de dois espaços entre si',
      'Copiar - Copia o primeiro save escolhido para o segundo espaço escolhido',
      'Apagar - Apaga o save escolhido']
def segmentos(q, gap=12):
    A = np.asarray(q)[..., 3] > 40; cols = np.where(A.any(0))[0]; seg = [[cols[0], cols[0]]]
    for c in cols[1:]:
        if c - seg[-1][1] > gap: seg.append([c, c])
        else: seg[-1][1] = c
    return [(a, b + 1) for a, b in seg]
def linha(q, x0, x1, en, pt, centro=True):
    c = Image.new('RGBA', q.size, (0, 0, 0, 0)); c.paste(q.crop((x0, 0, x1, q.height)), (x0, 0))
    cal = texto.calibra(c, en, fontes=('ss3sb',), tams=range(13, 18), sxs=(0.8, 0.85, 0.9, 0.95, 1.0, 1.05), rs=(1,), tracks=(0, 0.5, 1.0, 1.5, 2.0), tol=0.04)
    est = texto.estilo(c, en, cal); est['co'] = CO; est['cf'] = np.array([255., 255., 255.]); est, err = texto.refina(c, en, est, 1)
    sx = est['sx']
    while True:
        img, w = texto.desenha(pt, est, q.size, alinha='centro' if centro else 'esq', sx=sx)
        bb = img.getchannel('A').getbbox()
        if (bb[0] >= 1 and bb[2] <= q.width - 1) or sx < 0.7: break
        sx -= 0.02
    return img, texto.desenha(en, est, q.size, alinha='centro' if centro else 'esq')[0], cal, err, sx
def est_co(q):
    a = np.asarray(q).astype(int); m = (a[..., 3] > 200) & (a[..., :3].max(-1) < 150)
    return np.median(a[m][:, :3], 0) if m.any() else None
rows = []
for n in ('mn_sva_info00', 'mn_svb_info00'):
    CO = np.array([8., 65., 161.]) if 'sva' in n else np.array([152., 72., 76.])
    Q = g00.quadros(os.path.join(G, n + '.g00'))
    for i, (reg, q) in enumerate(Q):
        if i == 0:
            sg = segmentos(q); print(n, sg)
            a, b = sg[-1]   # descrição
            img, ie, cal, err, sx = linha(q, a, b, EN[0], PT[0], centro=False)
            # "Page" -> "Pág." no mesmo começo; "/20" fica como está
            p0, p1 = sg[0]
            c = Image.new('RGBA', q.size, (0, 0, 0, 0)); c.paste(q.crop((p0, 0, p1, q.height)), (p0, 0))
            est = texto.estilo(c, 'Page', (0,) + cal[1:]); est['co'] = CO; est['cf'] = np.array([255., 255., 255.]); est, _ = texto.refina(c, 'Page', est, 1)
            pg, _ = texto.desenha('Pág.', est, q.size)
            meio = Image.new('RGBA', q.size, (0, 0, 0, 0)); meio.paste(q.crop((p1, 0, a - 2, q.height)), (p1, 0))
            img = Image.alpha_composite(Image.alpha_composite(img, pg), meio)
        else:
            img, ie, cal, err, sx = linha(q, 0, q.width, EN[i], PT[i])
        img.save(OUT + '%s__%d.png' % (n, i)); rows.append([q, ie, img]); print(n, i, cal[1:7], round(err, 1), round(sx, 2), est_co(q))
folha.folha(rows, (RAIZ + r'/imagens/zoom/info.png'), esc=2)
