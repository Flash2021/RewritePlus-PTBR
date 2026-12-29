import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
"""Acha as frases em inglês de um vídeo de letra (kfx) por patamares da máscara.

Uso: python analisa2.py original.omv pasta_saida
Gera em pasta_saida:
  linhas.json  - frases (patamares): início/fim, quadro do meio, caixa, cores do quadro do meio
  fades.npy    - opacidade de cada frase em cada quadro (N x frases), por mínimos quadrados
  folhaNN.png  - parte de cima (letra JP) + bloco de cor da frase, para transcrever
Considera o bloco de cor nas linhas 600-719 e a máscara (plano V) nas linhas 840-959.
"""
import os, sys, json, subprocess
import numpy as np
from collections import Counter
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import omv

EXTRA = [0]
FF = os.environ.get('FFMPEG', 'ffmpeg')


def decodifica(ogv, W, H, filtro=None, cb=None, idx=None):
    """Decodifica na ordem dos pacotes (passthrough). idx = índices dos quadros com pacote não vazio;
    os quadros de pacote vazio repetem a imagem anterior (cb é chamado para eles também)."""
    cmd = [FF, '-v', 'error', '-i', ogv, '-fps_mode', 'passthrough']
    if filtro:
        cmd += ['-vf', filtro]
    p = subprocess.Popen(cmd + ['-pix_fmt', 'yuv444p', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    sz = W * H * 3
    n = 0; k = 0; prox = list(idx) + [None]
    while True:
        b = p.stdout.read(sz)
        if len(b) < sz:
            break
        f = np.frombuffer(b, np.uint8).reshape(3, H, W)
        fim = prox[k + 1] if prox[k + 1] is not None else idx[-1] + 1 + EXTRA[0]
        para = False
        for q in range(prox[k], fim):
            if cb(q, f) is False:
                para = True; break
        k += 1
        if para or k >= len(idx):
            p.kill(); break
    p.wait()
    return k


def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    h, pages, frames, og = omv.le_omv(src)
    idp = omv.pacotes_ogg(og[:8192])[0]
    W = int.from_bytes(idp[14:17], 'big'); H = int.from_bytes(idp[17:20], 'big')
    ogv = os.path.join(out, 'tmp.ogv'); open(ogv, 'wb').write(og)
    pk = omv.pacotes_ogg(og)[3:]
    N = len(pk)
    idx = [i for i in range(N) if len(pk[i])]
    EXTRA[0] = N - 1 - idx[-1]
    M = np.zeros((N, 60, 640), np.uint8)

    def pega(n, f):
        if n < N:
            M[n] = f[2, ::2, ::2]
    n = decodifica(ogv, 1280, 120, 'crop=1280:120:0:840', pega, idx)
    print('pacotes decodificados', n, 'de', len(idx), 'quadros', N)
    s = M.reshape(N, -1).sum(1, dtype=np.int64)
    # patamares: s estável (±1%) por 6+ quadros
    pl = []
    i = 0
    while i < N:
        j = i
        while j + 1 < N and abs(int(s[j + 1]) - int(s[i])) <= 0.01 * max(int(s[i]), 1):
            j += 1
        if j - i >= 5 and s[i] > 20000:
            pl.append([i, j])
        i = j + 1
    # junta patamares vizinhos com a mesma forma (ex.: brilho que oscila)
    bin_ = lambda k: M[(pl[k][0] + pl[k][1]) // 2] > 64
    m2 = []
    for k in range(len(pl)):
        if m2:
            a = M[(m2[-1][0] + m2[-1][1]) // 2] > 64; b = bin_(k)
            if (a ^ b).sum() < 0.05 * (a | b).sum() and pl[k][0] - m2[-1][1] < 15:
                m2[-1][1] = pl[k][1]
                continue
        m2.append(list(pl[k]))
    pl = [p for p in m2 if p[1] - p[0] >= 12]  # patamar curto = troca de frase, não é frase
    print('frases', len(pl))
    T = np.stack([M[(a + b) // 2].astype(np.float32).ravel() for a, b in pl], 1)
    F = np.zeros((N, len(pl)), np.float32)
    for i in range(N):
        if s[i] < 3000:
            continue
        c = [k for k, (a, b) in enumerate(pl) if a - 25 <= i <= b + 25]
        if not c:
            continue
        x = np.linalg.lstsq(T[:, c], M[i].astype(np.float32).ravel(), rcond=None)[0]
        F[i, c] = np.clip(x, 0, 1.2)
    np.save(os.path.join(out, 'fades.npy'), F)
    meios = [(a + b) // 2 for a, b in pl]
    cache = {}
    alvo = set(meios)

    def pega2(n, f):
        if n in alvo:
            cache[n] = f.copy()
        if len(cache) == len(alvo):
            return False
    decodifica(ogv, W, H, None, pega2, idx)
    info = []
    for k, (a, b) in enumerate(pl):
        f = cache[meios[k]].astype(int)
        C = f[:, 600:720, :1280]; Mk = f[2, 840:960, :1280]
        full = Mk > 245
        Y = C[0]
        ring = full & (Y < 150); fill = full & (Y > 200)
        rc = Counter(map(tuple, C[:, ring].T)).most_common(1)
        fc = Counter(map(tuple, C[:, fill].T)).most_common(1)
        ys, xs = np.where(Mk > 128)
        nz = np.where(F[:, k] > 0.02)[0]
        info.append({'n': k + 1, 'ini': int(nz.min()), 'fim': int(nz.max()), 'patamar': [a, b], 'meio': meios[k],
                     'contorno': [int(v) for v in rc[0][0]] if rc else None,
                     'preench': [int(v) for v in fc[0][0]] if fc else None,
                     'caixa': [int(ys.min()) + 840, int(ys.max()) + 840, int(xs.min()), int(xs.max())]})
    json.dump({'W': W, 'H': H, 'N': N, 'linhas': info}, open(os.path.join(out, 'linhas.json'), 'w'), indent=1)
    por = 5
    for fo in range(0, len(info), por):
        parte = info[fo:fo + por]
        sh = Image.new('L', (1280, 230 * len(parte)), 0)
        for k, l in enumerate(parte):
            f = cache[l['meio']]
            sh.paste(Image.fromarray(f[0, 0:100, :1280]), (0, 230 * k))
            sh.paste(Image.fromarray(f[0, 600:720, :1280]), (0, 230 * k + 105))
        sh.save(os.path.join(out, 'folha%02d.png' % (fo // por)))
    os.remove(ogv)
    for l in info:
        print(l['n'], l['ini'], l['fim'], l['patamar'], 'cont', l['contorno'], 'pre', l['preench'], 'caixa', l['caixa'])


if __name__ == '__main__':
    main()
