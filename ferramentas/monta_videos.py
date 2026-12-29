# -*- coding: utf-8 -*-
"""Monta os 13 vídeos traduzidos sem refazê-los: aplica os remendos publicados na Release v1.0
(RewritePlus_PTBR_v1.0_remendos_videos.zip) aos vídeos originais de backup/omv_original.

uso: python ferramentas/monta_videos.py [zip]     (sem zip: baixa da Release do GitHub)
Rode antes ferramentas/copia_originais.py.

Cria:
  instalador/videos/*.omvp   os remendos (o monta_instalador usa)
  videos/saida/*.omv         os vídeos traduzidos, conferidos pelo SHA-1 do instalador/manifesto.txt
"""
import hashlib, os, sys, urllib.request, zipfile
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'instalador', 'ferramentas'))
from faz_remendo import aplica
URL = 'https://github.com/Flash2021/RewritePlus-PTBR/releases/download/v1.0/RewritePlus_PTBR_v1.0_remendos_videos.zip'
SHA256_ZIP = '93fa818b30e31151a67fef33304c366ff82522fce92513004682ea58c37d8883'
sha1 = lambda b: hashlib.sha1(b).hexdigest()

z = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'backup', 'remendos_videos.zip')
if not os.path.exists(z):
    print('baixando', URL); os.makedirs(os.path.dirname(z), exist_ok=True)
    urllib.request.urlretrieve(URL, z + '.parcial'); os.replace(z + '.parcial', z)
h = hashlib.sha256()
with open(z, 'rb') as f:
    for b in iter(lambda: f.read(1 << 24), b''): h.update(b)
if h.hexdigest() != SHA256_ZIP: sys.exit('o zip dos remendos não confere (sha256 %s)' % h.hexdigest())

man = {}
for l in open(os.path.join(RAIZ, 'instalador', 'manifesto.txt'), encoding='utf-8'):
    c = l.rstrip('\r\n').split('|')
    if c[0] == 'P': man[os.path.basename(c[1].replace('\\', '/'))] = (c[2], c[3])
V = os.path.join(RAIZ, 'instalador', 'videos'); S = os.path.join(RAIZ, 'videos', 'saida')
os.makedirs(V, exist_ok=True); os.makedirs(S, exist_ok=True)
with zipfile.ZipFile(z) as zz: zz.extractall(V)
ruins = 0
for v, (so, sp) in sorted(man.items()):
    o = open(os.path.join(RAIZ, 'backup', 'omv_original', v), 'rb').read()
    if sha1(o) != so: print(v, ': original não confere (rode copia_originais.py)'); ruins += 1; continue
    t = aplica(o, os.path.join(V, v[:-4] + '.omvp'))
    if sha1(t) != sp: print(v, ': ERRO, traduzido não confere'); ruins += 1; continue
    open(os.path.join(S, v), 'wb').write(t); print(v, 'ok')
print('%d vídeos montados, %d problemas' % (len(man) - ruins, ruins))
sys.exit(1 if ruins else 0)
