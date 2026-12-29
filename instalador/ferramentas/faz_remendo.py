# -*- coding: utf-8 -*-
"""Gera o "remendo" de um vídeo .omv: original + remendo = vídeo traduzido.

Formato (little-endian):
  'OMVP' + u32 versão(1) + u64 tamanho final
  ops: u8 tipo; tipo 0 = COPIA (u64 posição no original, u64 tamanho)
                tipo 1 = BYTES (u64 tamanho + os bytes)
                tipo 2 = FIM
Os pacotes Theora iguais ao original são copiados do arquivo original do
usuário; só vão no remendo os pacotes refeitos e os cabeçalhos/tabelas.

uso: python faz_remendo.py original.omv traduzido.omv saida.omvp
"""
import struct, sys, hashlib, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'videos'))
import omv


def pedacos(d):
    """Lista (pos_absoluta, tamanho, pacote, pos_no_pacote) de cada trecho de
    corpo de página, e a lista de pacotes em bytes."""
    h = struct.unpack('<42I', d[:0xa8])
    o = 0xa8 + h[19] * 28 + h[20] * 32
    p = o
    out = []
    pk = []
    cur = 0      # tamanho acumulado do pacote atual
    idx = 0
    buf = []
    while p < len(d):
        assert d[p:p + 4] == b'OggS'
        ns = d[p + 26]
        segs = d[p + 27:p + 27 + ns]
        q = p + 27 + ns
        run_ini = q; run_len = 0; run_off = cur
        for s in segs:
            run_len += s; cur += s; q += s
            if s < 255:
                out.append((run_ini, run_len, idx, run_off))
                buf.append(d[run_ini:run_ini + run_len])
                pk.append(b''.join(buf)); buf = []
                idx += 1; cur = 0
                run_ini = q; run_len = 0; run_off = 0
        if run_len:
            out.append((run_ini, run_len, idx, run_off))
            buf.append(d[run_ini:run_ini + run_len])
        p = q
    assert not buf
    return o, out, pk


def gera(orig, trad):
    O = open(orig, 'rb').read(); T = open(trad, 'rb').read()
    _, po, pko = pedacos(O)
    ot, pt, pkt = pedacos(T)
    # onde está cada pacote do original: lista de (pos, tam, off)
    onde = {}
    for pos, tam, i, off in po:
        onde.setdefault(i, []).append((pos, tam, off))
    iguais = set(i for i in range(min(len(pko), len(pkt))) if pko[i] == pkt[i])
    ops = []

    def copia(pos, n):
        if ops and ops[-1][0] == 0 and ops[-1][1] + ops[-1][2] == pos:
            ops[-1][2] += n
        else:
            ops.append([0, pos, n])

    def byts(b):
        if ops and ops[-1][0] == 1:
            ops[-1][1] += b
        else:
            ops.append([1, bytearray(b)])

    cursor = 0
    for pos, tam, i, off in pt:
        if cursor < pos:
            byts(T[cursor:pos])
        if i in iguais:
            a, b = off, off + tam
            for p0, t0, o0 in onde[i]:
                lo, hi = max(a, o0), min(b, o0 + t0)
                if lo < hi:
                    copia(p0 + (lo - o0), hi - lo)
        else:
            byts(T[pos:pos + tam])
        cursor = pos + tam
    if cursor < len(T):
        byts(T[cursor:])
    return ops, len(T), len(iguais), len(pkt), O, T


def grava(ops, tam, saida):
    with open(saida, 'wb') as f:
        f.write(b'OMVP' + struct.pack('<IQ', 1, tam))
        for op in ops:
            if op[0] == 0:
                f.write(struct.pack('<BQQ', 0, op[1], op[2]))
            else:
                f.write(struct.pack('<BQ', 1, len(op[1]))); f.write(op[1])
        f.write(b'\x02')


def aplica(orig_bytes, remendo):
    r = open(remendo, 'rb').read()
    assert r[:4] == b'OMVP'
    ver, tam = struct.unpack('<IQ', r[4:16]); p = 16
    out = bytearray()
    while True:
        t = r[p]; p += 1
        if t == 2: break
        if t == 0:
            a, n = struct.unpack('<QQ', r[p:p + 16]); p += 16; out += orig_bytes[a:a + n]
        else:
            n, = struct.unpack('<Q', r[p:p + 8]); p += 8; out += r[p:p + n]; p += n
    assert len(out) == tam
    return bytes(out)


if __name__ == '__main__':
    orig, trad, saida = sys.argv[1:4]
    ops, tam, ig, tot, O, T = gera(orig, trad)
    grava(ops, tam, saida)
    ok = hashlib.sha1(aplica(O, saida)).hexdigest() == hashlib.sha1(T).hexdigest()
    print('%s: pacotes iguais %d/%d, remendo %.1f MB (traduzido %.1f MB), ops %d, %s' % (
        os.path.basename(trad), ig, tot, os.path.getsize(saida) / 1e6, len(T) / 1e6, len(ops), 'CONFERE' if ok else 'ERRO'))
    if not ok: sys.exit(1)
