# Gravador do SceneEN.pck - Rewrite+ PT-BR
# Só as cenas alteradas são recomprimidas; as outras mantêm os bytes originais.
import struct, sys
from siglus import *

def lzss_comp(b):
    """LZSS do Siglus: bit 1 = literal, bit 0 = u16 (offset<<4 | len-2), offset 1..4095, len 2..17."""
    out = bytearray(8); i = 0; n = len(b)
    while i < n:
        fpos = len(out); out.append(0); flag = 0
        for bit in range(8):
            if i >= n: break
            lo = max(0, i - 4095); best = 0; bpos = 0; L = 2
            while L <= 17 and i + L <= n:
                p = b.rfind(b[i:i+L], lo, i + L - 1)
                if p < 0: break
                best, bpos = L, p; L += 1
            if best >= 2:
                t = ((i - bpos) << 4) | (best - 2)
                out += bytes((t & 0xFF, t >> 8)); i += best
            else:
                flag |= 1 << bit; out.append(b[i]); i += 1
        out[fpos] = flag
    struct.pack_into('<II', out, 0, len(out), n)
    return bytes(out)

def monta_cena(s, novos):
    """Remonta a cena descomprimida com a lista nova de textos (mesma quantidade e ordem)."""
    h = cab(s)
    io, n = h['str_index']; so, _ = h['str_list']
    assert len(novos) == n, (len(novos), n)
    # fim da área de textos = início da seção seguinte
    fim = min(o for k, (o, c) in h.items() if o > so) if any(o > so for o, c in h.values()) else len(s)
    idx = bytearray(); lst = bytearray(); pos = 0
    for i, t in enumerate(novos):
        key = (0x7087 * i) & 0xFFFF
        cs = [ord(c) ^ key for c in t]
        assert all(c < 0x10000 for c in cs)
        idx += struct.pack('<II', pos, len(cs)); lst += struct.pack('<%dH' % len(cs), *cs); pos += len(cs)
    assert io + 8*n == so, 'índice não está colado na lista'
    novo = bytearray(s[:io]) + idx + lst + s[fim:]
    delta = (so + len(lst)) - fim
    for k_i, k in enumerate(CAMPOS):
        o, c = struct.unpack_from('<II', novo, 4 + 8*k_i)
        if o >= fim and not (k == 'str_list'):
            struct.pack_into('<I', novo, 4 + 8*k_i, o + delta)
    return bytes(novo)

def acha_fatias(s):
    """Prólogos (sys50_ef00_ev10/11): acha, no bytecode, a quantidade de fatias de 33 px mostrada
    em cada frase: sequência de push int (k, 0, 0, 0|1, contagem). Devolve [(offset, k, contagem)]."""
    import re
    h = cab(s); bo, bl = h['bytecode']; bc = s[bo:bo + bl]
    ps = [(m.start(), struct.unpack_from('<i', bc, m.start() + 5)[0])
          for m in re.finditer(re.escape(b'\x02\x0a\x00\x00\x00'), bc)]
    out = []
    for j in range(len(ps) - 4):
        o = [p[0] for p in ps[j:j + 5]]; v = [p[1] for p in ps[j:j + 5]]
        if all(o[t + 1] - o[t] == 9 for t in range(4)) and v[1] == 0 and v[2] == 0 and v[3] in (0, 1) \
                and v[0] == len(out) and 0 < v[4] <= 40:
            out.append((bo + o[4] + 5, v[0], v[4]))
    return out

def ajusta_fatias(s, novas):
    s = bytearray(s); ach = acha_fatias(bytes(s))
    assert len(ach) == len(novas), (len(ach), len(novas))
    for (off, k, c), n in zip(ach, novas):
        struct.pack_into('<i', s, off, n)
    return bytes(s)

FATIAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fatias_prologo.json')

def grava_pck(saida, trocas, origem=None):
    """trocas = {nome_da_cena: lista de textos}. Grava o .pck novo em 'saida'."""
    d = open(origem or BASE + '/backup/SceneEN.pck', 'rb').read()
    P = pares(d, 10)
    ni, nn = P[6]; ns, _ = P[7]
    nomes = []
    for i in range(nn):
        o, l = struct.unpack_from('<II', d, ni+8*i)
        nomes.append(d[ns+o*2:ns+(o+l)*2].decode('utf-16le'))
    di, dn = P[8]; ds, _ = P[9]
    ix = [struct.unpack_from('<II', d, di+8*i) for i in range(dn)]
    fim_dados = ds + max(o+l for o, l in ix)
    import json
    fatias = json.load(open(FATIAS)) if os.path.exists(FATIAS) else {}
    k = chave(); blocos = []
    for i, (o, l) in enumerate(ix):
        bruto = d[ds+o:ds+o+l]
        if nomes[i] in trocas or nomes[i] in fatias:
            s = lzss_dec(xor(bruto, k))
            if nomes[i] in fatias:
                s = ajusta_fatias(s, fatias[nomes[i]])
            if nomes[i] in trocas:
                s = monta_cena(s, trocas[nomes[i]])
            bruto = xor(lzss_comp(s), k)
        blocos.append(bruto)
    novo = bytearray(d[:ds]); pos = 0
    for i, b in enumerate(blocos):
        struct.pack_into('<II', novo, di+8*i, pos, len(b)); pos += len(b)
    for b in blocos: novo += b
    novo += d[fim_dados:]          # código-fonte cifrado que vem no fim: mantido como está
    open(saida, 'wb').write(novo)
    return len(novo)
