# Gravador de .g00 tipo 2 (SiglusEngine) - Rewrite+ PT-BR
# Mantém cabeçalho e tabela de regiões; cada região vira uma parte única (BGRA, tr=1).
import struct, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import g00
from PIL import Image

def lzss_rapido(b):
    """LZSS válido só com literais (bit 1 = literal). Grande, mas rápido e seguro."""
    out = bytearray(8)
    for i in range(0, len(b), 8):
        ch = b[i:i+8]
        out.append((1 << len(ch)) - 1); out += ch
    struct.pack_into('<II', out, 0, len(out), len(b))
    return bytes(out)

def lzss(b):
    try:
        from grava import lzss_comp
        return lzss_comp(b)
    except Exception: pass
    return lzss_rapido(b)

def grava(origem, saida, novas):
    """novas = {indice: imagem RGBA do tamanho do QUADRO (g00.quadros)}; as outras ficam como estão."""
    b = open(origem, 'rb').read()
    assert b[0] == 2, 'só tipo 2'
    nr = struct.unpack_from('<I', b, 5)[0]
    p = 9 + 24*nr
    csz, dsz = struct.unpack_from('<II', b, p)
    d = g00.lzss(b, p+8, dsz, 1)
    cnt = struct.unpack_from('<I', d, 0)[0]
    blocos = []
    for i in range(cnt):
        o, l = struct.unpack_from('<II', d, 4+8*i)
        blk = d[o:o+l]
        if i in novas and l:
            im = novas[i].convert('RGBA')
            cab = bytearray(blk[:0x74])
            x1, y1, x2, y2 = struct.unpack_from('<4i', b, 9+24*i)
            assert im.size == (x2-x1+1, y2-y1+1), (i, im.size)
            bb = im.getchannel('A').getbbox() or (0, 0, 1, 1)
            rx, ry, rw, rh = bb[0], bb[1], bb[2]-bb[0], bb[3]-bb[1]
            im = im.crop(bb)
            struct.pack_into('<H', cab, 2, 1)
            struct.pack_into('<4i', cab, 4, rx, ry, rw, rh)
            parte = bytearray(0x5C)
            struct.pack_into('<5H', parte, 0, rx, ry, 1, rw, rh)
            px = im.tobytes('raw', 'BGRA')
            blk = bytes(cab) + bytes(parte) + px
        blocos.append(blk)
    corpo = bytearray(struct.pack('<I', cnt)); pos = 4 + 8*cnt
    tab = bytearray()
    for blk in blocos:
        tab += struct.pack('<II', pos if blk else 0, len(blk)); pos += len(blk)
    corpo += tab
    for blk in blocos: corpo += blk
    comp = lzss(bytes(corpo))
    os.makedirs(os.path.dirname(saida) or '.', exist_ok=True)
    open(saida, 'wb').write(b[:p] + comp)

def grava_tipo0(origem, saida, im):
    b = open(origem, 'rb').read(); assert b[0] == 0
    w, h = struct.unpack_from('<HH', b, 1); assert im.size == (w, h)
    px = im.convert('RGB').tobytes('raw', 'BGR')
    # LZSS tipo 0 em unidades de 3 bytes: só literais
    out = bytearray(8)
    for i in range(0, len(px), 24):
        ch = px[i:i+24]; out.append((1 << (len(ch)//3)) - 1); out += ch
    # o motor descomprime para 4 bytes por pixel (BGR + alfa): o tamanho final é w*h*4, não len(px)
    struct.pack_into('<II', out, 0, len(out), w * h * 4)
    open(saida, 'wb').write(b[:5] + bytes(out))

def grava_unica(origem, saida, im):
    """Imagem tipo 2 de UMA região: troca a imagem inteira, podendo mudar o tamanho."""
    b = bytearray(open(origem, 'rb').read()); assert b[0] == 2
    nr = struct.unpack_from('<I', b, 5)[0]; assert nr == 1
    p = 9 + 24*nr
    csz, dsz = struct.unpack_from('<II', b, p)
    d = g00.lzss(bytes(b), p+8, dsz, 1)
    o, l = struct.unpack_from('<II', d, 4)
    cab = bytearray(d[o:o+0x74])
    w, h = im.size
    struct.pack_into('<HH', b, 1, w, h)
    x1, y1, x2, y2, ox, oy = struct.unpack_from('<6i', b, 9)
    struct.pack_into('<6i', b, 9, 0, 0, w-1, h-1, ox, oy)
    struct.pack_into('<H', cab, 2, 1)
    struct.pack_into('<4i', cab, 4, 0, 0, w, h)
    struct.pack_into('<ii', cab, 28, w, h)
    parte = bytearray(0x5C); struct.pack_into('<5H', parte, 0, 0, 0, 1, w, h)
    blk = bytes(cab) + bytes(parte) + im.convert('RGBA').tobytes('raw', 'BGRA')
    corpo = struct.pack('<III', 1, 12, len(blk)) + blk
    os.makedirs(os.path.dirname(saida) or '.', exist_ok=True)
    open(saida, 'wb').write(bytes(b[:p]) + lzss(corpo))

def grava_nova_tipo2(saida, im, modelo):
    """Cria um g00 tipo 2 de uma região (o motor lê pelo byte de tipo), usando o cabeçalho de região de 'modelo' (tipo 2, 1 região)."""
    b = bytearray(open(modelo, 'rb').read()); assert b[0] == 2 and struct.unpack_from('<I', b, 5)[0] == 1
    tmp = saida + '.tmp'; open(tmp, 'wb').write(bytes(b))
    grava_unica(tmp, saida, im); os.remove(tmp)
