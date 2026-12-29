"""ys00_en.omv -> versão PT.
Limpa o inglês queimado usando os quadros da versão japonesa (limpa.py) e desenha o português
(desenha.py). Só regrava os GOPs a partir do quadro INI (o cartão de título fica intacto).

uso:
  python ys00_pt.py previa  <quadros...> [--dir pasta]
  python ys00_pt.py grava   saida.omv [--proc 8]
"""
import os, sys, time, argparse, tempfile, subprocess
from multiprocessing import Pool
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
VID = os.path.dirname(AQUI)
sys.path.insert(0, AQUI); sys.path.insert(0, VID)
import omv
import op00_pt as O
import limpa as L
import desenha as D

W, H = 1280, 720
INI = 300            # antes disso: cartão de título, não mexe
JAN = 32             # janela de quadros vizinhos para a busca de fundo
EN_OGV = os.path.join(VID, 'analise', 'ys00_en_steam.ogv')
JP_OGV = os.path.join(VID, 'analise', 'ys00_steam.ogv')
ORIGINAL = os.path.join(VID, '..', 'backup', 'omv_original', 'ys00_en.omv')
FF = O.FF


def _abre(src, a, b):
    return subprocess.Popen([FF, '-v', 'error', '-i', src, '-vf', 'fps=30,trim=start_frame=%d:end_frame=%d' % (a, b),
                             '-fps_mode', 'passthrough', '-pix_fmt', 'yuv444p', '-f', 'rawvideo', '-'],
                            stdout=subprocess.PIPE, bufsize=W * H * 3 * 2)


def _pares(a, b):
    """gera (P, K, U) quadro a quadro, lendo EN e JP ao mesmo tempo"""
    sz = W * H * 3
    pe, pj = _abre(EN_OGV, a, b), _abre(JP_OGV, a, b)
    try:
        while True:
            x = pe.stdout.read(sz); y = pj.stdout.read(sz)
            if len(x) < sz or len(y) < sz:
                break
            e = np.frombuffer(x, np.uint8).reshape(3, H, W); j = np.frombuffer(y, np.uint8).reshape(3, H, W)
            yield L.parcial(e, j, *L.mascaras(e, j))
    finally:
        pe.stdout.close(); pj.stdout.close(); pe.wait(); pj.wait()


def limpa_faixa(a, b, log=None):
    """quadros limpos a..b (inclusive) -> dict n: yuv444"""
    a0 = max(0, a - JAN); b0 = b + JAN
    PK = list(_pares(a0, b0 + 1))      # só guarda o fundo parcial (P, K, U), não os quadros
    m = len(PK)
    out = {}
    for n in range(a, b + 1):
        c = n - a0
        P, K, U = PK[c]
        if not U.any():
            out[n] = P
            continue
        ordem = sorted([k for k in range(m) if k != c], key=lambda k: abs(k - c))
        viz = []
        for k in ordem:
            viz.append((PK[k][0], PK[k][1], (0, 0)))
            dy, dx, r = L.desloc_global(P, K, PK[k][0], PK[k][1])
            if (dy, dx) != (0, 0) and r > 0.5:
                viz.append((PK[k][0], PK[k][1], (dy, dx)))
        res, falta = L.busca(P, K, U, viz)
        out[n] = L.reconstroi(res, falta)
    return out


def previa(quadros, pasta):
    from PIL import Image
    os.makedirs(pasta, exist_ok=True)
    for n in quadros:
        t = time.time()
        lim = limpa_faixa(n, n)[n]
        fin = D.quadro(n, lim)
        e = O.faixa(EN_OGV, n, n + 1)[0]
        r = lambda y: np.clip(L.rgb(y), 0, 255).astype(np.uint8)
        Image.fromarray(np.vstack([r(e), r(fin)])).save(os.path.join(pasta, 'pt_%04d.png' % n))
        print(n, '%.1fs' % (time.time() - t), flush=True)


PEDACOS = os.path.join(VID, 'saida', 'ys00_pedacos')


def trabalha(arg):
    a, b, tmp, q = arg
    import pickle
    arq = os.path.join(PEDACOS, '%06d_%06d.pkl' % (a, b))
    if os.path.exists(arq):
        return a, pickle.load(open(arq, 'rb'))
    sai = os.path.join(tmp, 'out_%06d.ogv' % a)
    lim = limpa_faixa(a, b)
    enc = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv444p',
                            '-s', '%dx%d' % (W, H), '-r', '30', '-i', '-',
                            '-c:v', 'libtheora', '-q:v', str(q), '-g', '16', '-threads', '1',
                            '-fps_mode', 'passthrough', sai], stdin=subprocess.PIPE)
    for n in range(a, b + 1):
        enc.stdin.write(np.ascontiguousarray(D.quadro(n, lim[n])).tobytes())
    enc.stdin.close(); enc.wait()
    cod = omv.pacotes_ogg(open(sai, 'rb').read())[3:]
    assert len(cod) == b - a + 1, ('contagem', a, len(cod), b - a + 1)
    assert len(cod[0]) and not (cod[0][0] & 0x40), 'primeiro quadro não é chave'
    os.remove(sai)
    pickle.dump(cod, open(arq + '.tmp', 'wb')); os.replace(arq + '.tmp', arq)
    return a, cod


def grava(saida, proc, q=9, tam=64):
    t0 = time.time()
    d = open(ORIGINAL, 'rb').read()
    h, pages, frames, og = omv.le_omv(d)
    serial = omv.paginas_ogg(og[:200])[0][2]
    pk = omv.pacotes_ogg(og)
    hdr, dados = pk[:3], pk[3:]
    N = len(dados)
    kfs = [n for n in range(N) if len(dados[n]) and not (dados[n][0] & 0x40)]
    ini = max(k for k in kfs if k <= INI)
    # pedaços de ~tam quadros, cada um começando num quadro-chave original
    pedacos = []
    a = ini
    while a < N:
        b = min(N - 1, a + tam - 1)
        pedacos.append((a, b)); a = b + 1
    print('quadros %d, regravar %d..%d em %d pedaços' % (N, ini, N - 1, len(pedacos)), flush=True)
    tmp = tempfile.mkdtemp(prefix='ys00_')
    novos = {}
    os.makedirs(PEDACOS, exist_ok=True)
    with Pool(proc, maxtasksperchild=1) as pool:
        for k, (a, pkts) in enumerate(pool.imap_unordered(trabalha, [(a, b, tmp, q) for a, b in pedacos])):
            novos[a] = pkts
            print('  %d/%d  %.0f s' % (k + 1, len(pedacos), time.time() - t0), flush=True)
    saida_p = list(dados)
    for a, b in pedacos:
        saida_p[a:b + 1] = novos[a]
    res = omv.grava_omv(h, serial, list(hdr) + saida_p, frames[0][3] & ~1, [x[3] for x in frames])
    open(saida, 'wb').write(res)
    os.rmdir(tmp)
    print('pronto em %.1f s: %s (%d bytes, original %d)' % (time.time() - t0, saida, len(res), len(d)))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('acao')
    ap.add_argument('resto', nargs='*')
    ap.add_argument('--proc', type=int, default=8)
    ap.add_argument('--q', type=int, default=9)
    ap.add_argument('--dir', default='.')
    a = ap.parse_args()
    if a.acao == 'previa':
        previa([int(x) for x in a.resto], a.dir)
    elif a.acao == 'grava':
        grava(a.resto[0], a.proc, a.q)
