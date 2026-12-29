# Leitor de imagens .g00 (SiglusEngine) - Rewrite+ PT-BR
import struct, sys
from PIL import Image

def lzss(b, p, dsz, unit=1):
    """LZSS do Siglus. unit=1 (bytes) ou 3 (tipo 0: pixel BGR)."""
    out = bytearray()
    end = len(b)
    while len(out) < dsz and p < end:
        f = b[p]; p += 1
        for _ in range(8):
            if len(out) >= dsz or p >= end: break
            if f & 1:
                out += b[p:p+unit]; p += unit
            else:
                t = b[p] | (b[p+1] << 8); p += 2
                if unit == 1:
                    off, ln = t >> 4, (t & 0xF) + 2
                else:
                    off, ln = (t >> 4) * unit, ((t & 0xF) + 1) * unit
                s = len(out) - off
                for j in range(ln): out.append(out[s+j])
            f >>= 1
    return bytes(out)

def le(caminho):
    """Devolve (lista de (região, imagem RGBA ou None), largura, altura)."""
    b = open(caminho, 'rb').read()
    tp = b[0]; w, h = struct.unpack_from('<HH', b, 1)
    if tp == 0:
        csz, dsz = struct.unpack_from('<II', b, 5)
        px = lzss(b, 13, dsz, 3)
        im = Image.frombytes('RGB', (w, h), px, 'raw', 'BGR')
        return [((0, 0, w-1, h-1, 0, 0), im.convert('RGBA'))], w, h
    if tp == 1:
        csz, dsz = struct.unpack_from('<II', b, 5)
        d = lzss(b, 13, dsz, 1)
        n = struct.unpack_from('<H', d, 0)[0]
        pal = [struct.unpack_from('<4B', d, 2+4*i) for i in range(n)]
        idx = d[2+4*n:2+4*n+w*h]
        im = Image.new('RGBA', (w, h))
        im.putdata([(p[2], p[1], p[0], p[3]) for p in (pal[i] for i in idx)])
        return [((0, 0, w-1, h-1, 0, 0), im)], w, h
    if tp == 2:
        nr = struct.unpack_from('<I', b, 5)[0]
        regs = [struct.unpack_from('<6i', b, 9+24*i) for i in range(nr)]
        p = 9 + 24*nr
        csz, dsz = struct.unpack_from('<II', b, p)
        d = lzss(b, p+8, dsz, 1)
        cnt = struct.unpack_from('<I', d, 0)[0]
        res = []
        for i in range(cnt):
            o, l = struct.unpack_from('<II', d, 4+8*i)
            reg = regs[i] if i < len(regs) else None
            if l == 0: res.append((reg, None)); continue
            rtype, parts = struct.unpack_from('<HH', d, o)
            rx, ry, rw, rh = struct.unpack_from('<4i', d, o+4)
            im = Image.new('RGBA', (max(rw,1), max(rh,1)), (0, 0, 0, 0))
            q = o + 0x74
            for _ in range(parts):
                px, py, tr, pw, ph = struct.unpack_from('<5H', d, q); q += 0x5C
                part = Image.frombytes('RGBA', (pw, ph), d[q:q+pw*ph*4], 'raw', 'BGRA'); q += pw*ph*4
                im.paste(part, (px - rx, py - ry))
            im.info['pos'] = (rx, ry); im.info['cab'] = d[o:o+0x74]
            res.append((reg, im))
        return res, w, h
    raise ValueError('tipo %d' % tp)

def compoe(caminho):
    """Imagem inteira (regiões coladas no lugar)."""
    res, w, h = le(caminho)
    if len(res) == 1 and res[0][1] is not None:
        return res[0][1]
    tela = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for reg, im in res:
        if im is None or reg is None: continue
        tela.alpha_composite(im, (reg[0], reg[1]))
    return tela

if __name__ == '__main__':
    for c in sys.argv[1:]:
        res, w, h = le(c)
        print(c, w, h, len(res), [r for r, _ in res][:4])

def quadros(caminho):
    """Lista de (retângulo do quadro, imagem RGBA do tamanho do quadro com o conteúdo no lugar)."""
    res, w, h = le(caminho)
    out = []
    for reg, im in res:
        if reg is None: out.append((None, None)); continue
        x1, y1, x2, y2 = reg[:4]
        q = Image.new('RGBA', (x2-x1+1, y2-y1+1), (0, 0, 0, 0))
        if im is not None:
            q.paste(im, im.info.get('pos', (0, 0)))
        out.append((reg, q))
    return out
