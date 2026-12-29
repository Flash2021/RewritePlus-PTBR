import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Grava em traducao/saida/g00 todas as imagens prontas de imagens/pt (PNG do tamanho do quadro).
# Nome: <g00>.png (um quadro) ou <g00>__<n>.png (quadro n). Quadros sem PNG ficam como no original.
import sys, os, re, glob
sys.path.insert(0, (RAIZ + r'/ferramentas')); import g00, g00_grava
from PIL import Image, ImageChops
G = (RAIZ + '/backup/g00')
B = RAIZ
OUT = B + '/traducao/saida/g00'
os.makedirs(OUT, exist_ok=True)
por = {}
for f in glob.glob(B + '/imagens/pt/*.png'):
    m = re.match(r'(.+?)(?:__(\d+))?\.png$', os.path.basename(f))
    por.setdefault(m.group(1), {})[int(m.group(2) or 0)] = f
n_ok = 0
ORIG = B + '/backup/g00_original'   # a pasta do jogo pode já estar com as traduzidas: o original vem do backup
MODELO = ORIG + '/mn_ex_mm_info_label_bgm001.g00'
for nome, qs in sorted(por.items()):
    org = os.path.join(ORIG, nome + '.g00')
    if not os.path.exists(org): org = os.path.join(G, nome + '.g00')
    if open(org, 'rb').read(1)[0] == 0:
        g00_grava.grava_tipo0(org, OUT + '/' + nome + '.g00', Image.open(qs[0])); n_ok += 1; continue
    if open(org, 'rb').read(1)[0] == 1:   # tipo 1 (paleta): regrava como tipo 2 de uma região
        g00_grava.grava_nova_tipo2(OUT + '/' + nome + '.g00', Image.open(qs[0]).convert('RGBA'), MODELO)
        Q2 = g00.quadros(OUT + '/' + nome + '.g00'); assert ImageChops.difference(Q2[0][1], Image.open(qs[0]).convert('RGBA')).getbbox() is None, nome
        n_ok += 1; continue
    Q = g00.quadros(org)
    novas = {i: Image.open(f).convert('RGBA') for i, f in qs.items()}
    for i, im in novas.items(): assert im.size == Q[i][1].size, (nome, i, im.size, Q[i][1].size)
    g00_grava.grava(org, OUT + '/' + nome + '.g00', novas)
    Q2 = g00.quadros(OUT + '/' + nome + '.g00')
    for i, im in novas.items():
        assert ImageChops.difference(Q2[i][1], im).getbbox() is None or \
               ImageChops.difference(Q2[i][1].getchannel('A'), im.getchannel('A')).getbbox() is None, (nome, i)
    n_ok += 1
print('gravadas', n_ok)
