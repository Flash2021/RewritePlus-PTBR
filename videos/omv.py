"""Leitor/gravador do formato OMV (SiglusEngine, Rewrite+).

OMV = cabeçalho 0xa8 (42 uint32) + tabela de páginas (N x 7 uint32)
      + tabela de quadros (F x 8 uint32) + fluxo Ogg Theora.
"""
import struct, zlib

# ---------------- Ogg CRC ----------------
_T = []
for i in range(256):
    r = i << 24
    for _ in range(8):
        r = ((r << 1) ^ 0x04C11DB7) if r & 0x80000000 else (r << 1)
    _T.append(r & 0xffffffff)

def ogg_crc(b):
    c = 0
    for x in b:
        c = ((c << 8) ^ _T[((c >> 24) ^ x) & 0xff]) & 0xffffffff
    return c

_REV = bytes(int('{:08b}'.format(i)[::-1], 2) for i in range(256))

def ogg_crc_rapido(b):
    # CRC não refletido via zlib (refletido) com bits invertidos
    r = zlib.crc32(b.translate(_REV), 0xffffffff) ^ 0xffffffff
    return int('{:032b}'.format(r)[::-1], 2)


# ---------------- leitura ----------------
def le_omv(path_or_bytes):
    d = path_or_bytes if isinstance(path_or_bytes, (bytes, bytearray)) else open(path_or_bytes, 'rb').read()
    h = list(struct.unpack('<42I', d[:0xa8]))
    np_, nf = h[19], h[20]
    o = 0xa8
    pages = [struct.unpack('<7I', d[o + i * 28:o + i * 28 + 28]) for i in range(np_)]
    o += np_ * 28
    frames = [struct.unpack('<8I', d[o + i * 32:o + i * 32 + 32]) for i in range(nf)]
    o += nf * 32
    return h, pages, frames, bytes(d[o:])


def paginas_ogg(og):
    """Lista de (header_type, granule, serial, seq, segs, body)."""
    out = []
    p = 0
    while p < len(og):
        assert og[p:p + 4] == b'OggS', p
        ht = og[p + 5]
        gr = struct.unpack('<q', og[p + 6:p + 14])[0]
        ser, seq = struct.unpack('<II', og[p + 14:p + 22])
        ns = og[p + 26]
        segs = og[p + 27:p + 27 + ns]
        bl = sum(segs)
        body = og[p + 27 + ns:p + 27 + ns + bl]
        out.append((ht, gr, ser, seq, bytes(segs), bytes(body)))
        p += 27 + ns + bl
    return out


def pacotes_ogg(og):
    """Lista de pacotes (bytes) do fluxo, em ordem."""
    pk = []
    cur = bytearray()
    for ht, gr, ser, seq, segs, body in paginas_ogg(og):
        q = 0
        for s in segs:
            cur += body[q:q + s]
            q += s
            if s < 255:
                pk.append(bytes(cur))
                cur = bytearray()
    assert not cur
    return pk


# ---------------- gravação ----------------
def _pagina(ht, gr, ser, seq, segs, body):
    hdr = b'OggS' + bytes([0, ht]) + struct.pack('<qII', gr, ser, seq) + b'\0\0\0\0' + bytes([len(segs)]) + bytes(segs)
    raw = hdr + body
    c = ogg_crc_rapido(raw)
    return raw[:22] + struct.pack('<I', c) + raw[26:]


def monta_ogg(pacotes, serial, kfgshift, corpo=8100):
    """Pagina os pacotes como o original: id sozinho, comment+setup juntos,
    depois páginas de dados com corpo fixo (pacotes quebrados entre páginas).
    Devolve (ogg_bytes, info_paginas) onde info_paginas = lista de
    (offset, tamanho, seq, [quadros que começam na página])."""
    hdrs, dados = pacotes[:3], pacotes[3:]
    # granule de cada quadro (bitstream 3.2.1: quadros contados a partir de 1)
    kf = 0
    grs = []
    for i, p in enumerate(dados):
        if len(p) and not (p[0] & 0x40):  # keyframe
            kf = i
        if len(p) == 0:  # quadro repetido (pacote vazio) não é keyframe
            pass
        grs.append(((kf + 1) << kfgshift) | (i - kf))
    out = bytearray()
    info = []
    seq = 0

    def emite(ht, gr, segs, body, inicia, cont=False):
        nonlocal seq
        pg = _pagina(ht, gr, serial, seq, segs, body)
        info.append((len(out), len(pg), seq, inicia, cont))
        out.extend(pg)
        seq += 1

    def lac(n):
        s = [255] * (n // 255) + [n % 255]
        return s

    emite(2, 0, lac(len(hdrs[0])), hdrs[0], None)
    emite(0, 0, lac(len(hdrs[1])) + lac(len(hdrs[2])), hdrs[1] + hdrs[2], None)

    # páginas de dados: mesma regra do libogg (ogg_stream_pageout, nfill 4096)
    pag_ini = {}
    prim_pac = {}
    fila = []        # (lacing, índice do pacote, fatia de bytes)
    pend_ini = []    # pacotes que começam nos segmentos da fila
    cont = False

    def tenta(force):
        nonlocal fila, cont
        while fila:
            acc = 0; feitos = 0; just = 0; gr = -1; vals = 0; parar = False
            for vals in range(min(len(fila), 255) + 1):
                if vals == min(len(fila), 255):
                    break
                if acc > 4096 and just >= 4:
                    parar = True
                    break
                s, idx, ini, pedaco = fila[vals]
                acc += s
                if s < 255:
                    gr = grs[idx]; feitos += 1; just = feitos
                else:
                    just = 0
            if vals == 255:
                parar = True
            if not parar and not force:
                return
            tira = fila[:vals]
            fila = fila[vals:]
            fim = force and not fila
            ht = (1 if cont else 0) | (4 if fim else 0)
            prim_pac[len(info)] = tira[0][1]
            for x in tira:
                if x[2]:
                    pag_ini[x[1]] = len(info)
            emite(ht, gr, [x[0] for x in tira], b''.join(x[3] for x in tira),
                  [x[1] for x in tira if x[0] < 255], cont)
            cont = tira[-1][0] == 255

    for i, p in enumerate(dados):
        ls = lac(len(p))
        q = 0
        for k, s in enumerate(ls):
            fila.append((s, i, k == 0, p[q:q + s]))
            q += s
        tenta(i == len(dados) - 1)
    return bytes(out), info, pag_ini, prim_pac


def grava_omv(h_modelo, serial, pacotes, flag_base, flags=None, corpo=8100):
    h = list(h_modelo)
    idp = pacotes[0]
    kfgshift = ((idp[40] << 8 | idp[41]) >> 5) & 31
    og, info, pag_ini, prim_pac = monta_ogg(pacotes, serial, kfgshift, corpo)
    dados = pacotes[3:]
    nf = len(dados)
    frn, frd = struct.unpack('>II', pacotes[0][22:30])
    # tabela de páginas
    pt = []
    pag_do_quadro = {}
    for k, (off, tam, seq, ini, cont) in enumerate(info):
        if ini is None:
            pt.append((k, 0x100, tam, off, seq, 0xffffffff, 0xffffffff))
        else:
            for j, q in enumerate(ini):
                pag_do_quadro[q] = (k, j)
            if not cont:
                ult_nc = k
            else:
                if ini:
                    s0 = pag_ini[ini[0]]
                    ult_nc = pag_ini[prim_pac[s0]] if info[s0][4] else s0
                else:
                    ult_nc = pt[pag_ini[prim_pac[k]]][4]
            fim = 1 if k == len(info) - 1 else 0
            pt.append((k, (0 if cont else 0x100) | fim, tam, off, ult_nc, len(ini), ini[0] if ini else 0xffffffff))
    # tabela de quadros
    ft = []
    kf = 0
    for q in range(nf):
        p = dados[q]
        e_kf = len(p) > 0 and not (p[0] & 0x40)
        if e_kf:
            kf = q
        pg, j = pag_do_quadro[q]
        ms0 = 0 if q == 0 else int(q * (frd / frn) * 1000) + 1
        ms1 = int((q + 1) * (frd / frn) * 1000)
        fb = (flags[q] & ~1) if flags and q < len(flags) else flag_base
        ft.append((q, pg, j, fb | (1 if e_kf else 0), kf, pag_do_quadro[kf][0], ms0, ms1))
    h[19] = len(pt)
    h[20] = nf
    out = bytearray(struct.pack('<42I', *h))
    for x in pt:
        out += struct.pack('<7I', *x)
    for x in ft:
        out += struct.pack('<8I', *x)
    out += og
    return bytes(out)


def refaz(path):
    """Desmonta e remonta um OMV; devolve bytes novos (para testar)."""
    h, pages, frames, og = le_omv(path)
    pg = paginas_ogg(og)
    serial = pg[0][2]
    pk = pacotes_ogg(og)
    flag = frames[0][3] & ~1
    return grava_omv(h, serial, pk, flag, [x[3] for x in frames])
