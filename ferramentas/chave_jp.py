import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Descobre a chave de 16 bytes do Scene.pck japonês por frequência + cabeçalho LZSS conhecido
import struct, collections, sys
from siglus import *
JP = (JP_DIR + r'/Scene.pck')
d = open(JP, 'rb').read(); P = pares(d, 10)
di, dn = P[8]; ds, _ = P[9]; k = chave()
blocos = []
for i in range(dn):
    o, l = struct.unpack_from('<II', d, di+8*i)
    blocos.append(xor(d[ds+o:ds+o+l], k))
cont = [collections.Counter() for _ in range(16)]
for b in blocos:
    for j, x in enumerate(b): cont[j % 16][x] += 1
cand = [c.most_common(3) for c in cont]
# bytes 0-3 = tamanho comprimido conhecido
ks = [set() for _ in range(16)]
for b in blocos:
    t = struct.pack('<I', len(b))
    for j in range(4): ks[j].add(b[j] ^ t[j])
print('chave[0:4] pelo tamanho:', [sorted(x) for x in ks[:4]])
for j in range(16): print(j, [(hex(v), n) for v, n in cand[j]])
