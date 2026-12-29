import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Leitura do SceneEN.pck / GameexeEN.dat (SiglusEngine) - Rewrite+ PT-BR
import struct, os
JOGO = JOGO_DIR
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = os.path.join(BASE, 'backup', 'SiglusEngine_SteamEN.exe') if os.path.exists(os.path.join(BASE, 'backup', 'SiglusEngine_SteamEN.exe')) else JOGO + '/SiglusEngine_SteamEN.exe'

def chave():
    d = open(EXE, 'rb').read()
    i = d.find(bytes([0x70, 0xF8, 0xA6, 0xB0]))
    return d[i:i+256]

def xor(b, k):
    return bytes(x ^ k[i % len(k)] for i, x in enumerate(b))

def lzss_dec(b):
    csz, dsz = struct.unpack_from('<II', b, 0)
    out = bytearray(); p = 8
    while len(out) < dsz and p < csz:
        f = b[p]; p += 1
        for i in range(8):
            if len(out) >= dsz or p >= csz: break
            if f & 1:
                out.append(b[p]); p += 1
            else:
                t = b[p] | (b[p+1] << 8); p += 2
                off = t >> 4; ln = (t & 0xF) + 2
                s = len(out) - off
                for j in range(ln): out.append(out[s+j])
            f >>= 1
    return bytes(out)

def pares(b, n, pos=4):
    return [struct.unpack_from('<II', b, pos+8*i) for i in range(n)]

CAMPOS = ['bytecode','str_index','str_list','label','z_label','cmd_label','prop','prop_name_index','prop_name',
          'cmd','cmd_name_index','cmd_name','call_prop_name_index','call_prop_name','namae','read_flag']

def le_pck(caminho=None):
    d = open(caminho or BASE+'/backup/SceneEN.pck','rb').read()
    P = pares(d, 10)
    ni,nn = P[6]; ns,_ = P[7]
    nomes = []
    for i in range(nn):
        o,l = struct.unpack_from('<II', d, ni+8*i)
        nomes.append(d[ns+o*2:ns+(o+l)*2].decode('utf-16le'))
    di,dn = P[8]; ds,_ = P[9]
    k = chave(); cenas = []
    for i in range(dn):
        o,l = struct.unpack_from('<II', d, di+8*i)
        cenas.append(lzss_dec(xor(d[ds+o:ds+o+l], k)))
    return d, P, nomes, cenas

def cab(s):
    return dict(zip(CAMPOS, pares(s, 16)))

def textos(s):
    h = cab(s); io,n = h['str_index']; so,_ = h['str_list']
    out = []
    for i in range(n):
        o,l = struct.unpack_from('<II', s, io+8*i)
        cs = struct.unpack_from('<%dH' % l, s, so+o*2)
        key = (0x7087 * i) & 0xFFFF
        out.append(''.join(chr(c ^ key) for c in cs))
    return out

# Rewrite+ japonês (PC 2017): chave extra de 16 bytes, achada por frequência (chave_jp.py) e conferida
CHAVE_JP = bytes.fromhex('360fc9372eba09dce40df20023a36e94')

def le_pck_jp(caminho=BASE + '/original_jp/Scene.pck'):
    d = open(caminho, 'rb').read()
    P = pares(d, 10)
    ni,nn = P[6]; ns,_ = P[7]
    nomes = []
    for i in range(nn):
        o,l = struct.unpack_from('<II', d, ni+8*i)
        nomes.append(d[ns+o*2:ns+(o+l)*2].decode('utf-16le'))
    di,dn = P[8]; ds,_ = P[9]
    k = chave(); cenas = []
    for i in range(dn):
        o,l = struct.unpack_from('<II', d, di+8*i)
        cenas.append(lzss_dec(xor(xor(d[ds+o:ds+o+l], k), CHAVE_JP)))
    return d, P, nomes, cenas
