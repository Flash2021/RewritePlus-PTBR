import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
"""Acha as linhas em inglês de um vídeo de letra (kfx) e mede o estilo.

Uso: python analisa_kfx.py original.omv pasta_saida
Gera em pasta_saida:
  linhas.json   - janelas de cada linha (início/fim), quadro de referência, cores
  fades.npy     - opacidade de cada linha em cada quadro (N x linhas)
  folhaNN.png   - recortes (letra japonesa + linha inglesa) para transcrever
"""
import os, sys, json, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import omv

FF = os.environ.get('FFMPEG', 'ffmpeg')


def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    h, pages, frames, og = omv.le_omv(src)
    idp = omv.pacotes_ogg(og[:8192])[0]
    W = int.from_bytes(idp[14:17], 'big'); H = int.from_bytes(idp[17:20], 'big')
    ogv = os.path.join(out, 'tmp.ogv'); open(ogv, 'wb').write(og)
    N = len(frames)
    # 1ª passada: máscara da linha EN (V, linhas 840-959) reduzida 2x
    p = subprocess.Popen([FF, '-v', 'error', '-i', ogv, '-vf', 'crop=1280:120:0:840',
                          '-pix_fmt', 'yuv444p', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    sz = 1280 * 120 * 3
    M = np.zeros((N, 60, 640), np.uint8)
    n = 0
    while n < N:
        b = p.stdout.read(sz)
        if len(b) < sz: break
        M[n] = np.frombuffer(b, np.uint8).reshape(3, 120, 1280)[2, ::2, ::2]
        n += 1
    p.wait()
    print('quadros', n, 'de', N)
    s = M.reshape(N, -1).astype(np.int64).sum(1)
    # segmentação: quadros "cheios" parecidos formam uma linha
    bin_ = M > 16
    linhas = []
    cur = None
    for i in range(N):
        if s[i] < 2000:
            continue
        if cur is not None and i - cur['fim'] <= 2:
            ref = bin_[cur['ref']]
            u = (ref | bin_[i]).sum(); x = (ref ^ bin_[i]).sum()
            fora = (bin_[i] & ~ref).sum()
            if x <= 0.3 * u or fora < 0.1 * max(1, bin_[i].sum()):
                cur['fim'] = i
                if s[i] > s[cur['ref']]:
                    cur['ref'] = i
                continue
        cur = {'ini': i, 'fim': i, 'ref': i}
        linhas.append(cur)
    # descarta fragmentos curtos (fades) que não viram linha cheia
    linhas = [l for l in linhas if l['fim'] - l['ini'] >= 8]
    # funde linhas consecutivas com o mesmo texto
    m2 = []
    for l in linhas:
        if m2:
            a = bin_[m2[-1]['ref']]; b = bin_[l['ref']]
            if (a ^ b).sum() < 0.1 * (a | b).sum() and l['ini'] - m2[-1]['fim'] < 30:
                m2[-1]['fim'] = l['fim']
                continue
        m2.append(l)
    linhas = m2
    print('linhas', len(linhas))
    for l in linhas: print('  ', l, int(s[l['ref']]))
    # opacidade por mínimos quadrados entre os modelos vizinhos
    B = np.stack([M[l['ref']].astype(np.float32).ravel() for l in linhas], 1)
    F = np.zeros((N, len(linhas)), np.float32)
    for i in range(N):
        if s[i] < 500:
            continue
        cand = [k for k, l in enumerate(linhas) if l['ini'] - 40 <= i <= l['fim'] + 40]
        if not cand:
            continue
        x = np.linalg.lstsq(B[:, cand], M[i].astype(np.float32).ravel(), rcond=None)[0]
        F[i, cand] = np.clip(x, 0, 1.2)
    np.save(os.path.join(out, 'fades.npy'), F)
    # quadros de referência em resolução cheia (yuv) para cores e transcrição
    refs = sorted(set(l['ref'] for l in linhas))
    p = subprocess.Popen([FF, '-v', 'error', '-i', ogv, '-pix_fmt', 'yuv444p', '-f', 'rawvideo', '-'],
                         stdout=subprocess.PIPE)
    sz = W * H * 3
    cache = {}
    n = 0; k = 0
    while k < len(refs):
        b = p.stdout.read(sz)
        if len(b) < sz: break
        if n == refs[k]:
            cache[n] = np.frombuffer(b, np.uint8).reshape(3, H, W).copy(); k += 1
        n += 1
    p.kill()
    from collections import Counter
    info = []
    for j, l in enumerate(linhas):
        f = cache[l['ref']].astype(int)
        c = f[:, 600:720, :1280]; mk = f[2, 840:960, :1280]
        full = mk > 240
        ring = full & (c[0] < 160)
        fill = full & (c[0] > 200)
        rc = Counter(map(tuple, c[:, ring].T)).most_common(1)
        fc = Counter(map(tuple, c[:, fill].T)).most_common(1)
        ys, xs = np.where(mk > 128)
        nz = np.where(F[:, j] > 0.02)[0]
        info.append({'n': j + 1, 'ini': int(nz.min()), 'fim': int(nz.max()), 'ref': l['ref'],
                     'contorno': [int(v) for v in rc[0][0]] if rc else None,
                     'preench': [int(v) for v in fc[0][0]] if fc else None,
                     'caixa': [int(ys.min()) + 840, int(ys.max()) + 840, int(xs.min()), int(xs.max())]})
    json.dump({'W': W, 'H': H, 'N': N, 'linhas': info}, open(os.path.join(out, 'linhas.json'), 'w'), indent=1)

    def rgb(yuv):
        Y, U, V = [x.astype(float) for x in yuv]
        R = 1.164 * (Y - 16) + 1.596 * (V - 128); G = 1.164 * (Y - 16) - 0.392 * (U - 128) - 0.813 * (V - 128)
        Bc = 1.164 * (Y - 16) + 2.017 * (U - 128)
        return np.clip(np.stack([R, G, Bc], 2), 0, 255).astype(np.uint8)
    por = 6
    for fo in range(0, len(info), por):
        parte = info[fo:fo + por]
        sh = Image.new('RGB', (1280, 170 * len(parte)), (0, 0, 0))
        for k, l in enumerate(parte):
            f = cache[l['ref']]
            top = rgb(f[:, 0:110, :1280]); en = rgb(f[:, 650:710, :1280])
            sh.paste(Image.fromarray(top), (0, 170 * k))
            sh.paste(Image.fromarray(en), (0, 170 * k + 110))
        sh.save(os.path.join(out, 'folha%02d.png' % (fo // por)))
    os.remove(ogv)
    for l in info:
        print(l['n'], l['ini'], l['fim'], 'ref', l['ref'], 'cont', l['contorno'], 'pre', l['preench'], 'caixa', l['caixa'])


if __name__ == '__main__':
    main()
