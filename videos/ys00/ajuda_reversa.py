# -*- coding: utf-8 -*-
"""Ajudante: faz os pedaços que faltam DE TRÁS PRA FRENTE, em paralelo ao
'ys00_pt.py grava' (que vai de frente pra trás). Os dois gravam no mesmo cache
(PEDACOS) e o grava pula o que já existir. Não monta o .omv."""
import os, sys, time, tempfile
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ys00_pt as Y
import omv


def main(proc):
    d = open(Y.ORIGINAL, 'rb').read()
    h, pages, frames, og = omv.le_omv(d)
    dados = omv.pacotes_ogg(og)[3:]
    N = len(dados)
    kfs = [n for n in range(N) if len(dados[n]) and not (dados[n][0] & 0x40)]
    a = max(k for k in kfs if k <= Y.INI)
    ped = []
    while a < N:
        b = min(N - 1, a + 64 - 1); ped.append((a, b)); a = b + 1
    falta = [p for p in ped if not os.path.exists(os.path.join(Y.PEDACOS, '%06d_%06d.pkl' % p))]
    falta.reverse()
    print('faltam %d; ajudante pega do fim' % len(falta), flush=True)
    tmp = tempfile.mkdtemp(prefix='ys00r_')
    t0 = time.time()
    with Pool(proc, maxtasksperchild=1) as pool:
        for k, (a, _) in enumerate(pool.imap(Y.trabalha, [(a, b, tmp, 9) for a, b in falta])):
            print('  %06d pronto (%d)  %.0f s' % (a, k + 1, time.time() - t0), flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
