# -*- coding: utf-8 -*-
import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
_os.chdir(RAIZ)  # os caminhos dos .json de videos/letras são relativos à raiz do repositório
"""Troca as legendas em inglês queimadas no op00.omv (Steam) por português.

O fundo sem a legenda vem do op00.wmv japonês (mesma montagem, quadro a quadro),
corrigido localmente (ganho+desvio por canal) para casar com a cor da versão Steam;
só a vizinhança da legenda inglesa é trocada. A legenda PT é desenhada com a mesma
fonte (Gabriola) e com a animação medida na inglesa (deslize, desfoque e opacidade
quadro a quadro).

  python op00_pt.py analisa letras/op00.json      -> mede e grava parâmetros por quadro
  python op00_pt.py previa  letras/op00.json N... -> PNGs de conferência
  python op00_pt.py grava   letras/op00.json saida.omv [--proc 7]
"""
import json, os, sys, subprocess, tempfile, time, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
from multiprocessing import Pool

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import omv

FF = os.environ.get('FFMPEG', 'ffmpeg')
W, H = 1280, 720
SS = 4
BR = np.array([255, 128, 128.], np.float32)[:, None, None]
_fc = {}


def fonte(caminho, t):
    k = (caminho, round(t * SS, 2))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(caminho, k[1])
    return _fc[k]


def texto(s, cfg, x, base, y0, y1):
    """cobertura 0..1 da linha, só as linhas y0..y1-1 (x = início, base = linha de base).
    cfg['esp'] = espaço extra entre letras (px)"""
    im = Image.new('L', (W * SS, (y1 - y0) * SS))
    d = ImageDraw.Draw(im)
    neg = cfg.get('neg', 0)
    f = fonte(cfg['fonte'], cfg['tam'])
    sw = int(round(neg * SS))
    esp = cfg.get('esp', 0)
    if not esp:
        d.text((x * SS, (base - y0) * SS), s, font=f, fill=255, anchor='ls', stroke_width=sw, stroke_fill=255)
    else:
        xx = x * SS
        for i, ch in enumerate(s):
            d.text((xx, (base - y0) * SS), ch, font=f, fill=255, anchor='ls', stroke_width=sw, stroke_fill=255)
            par = s[i:i + 2]
            # avanço com kerning do par
            adv = f.getlength(par) - f.getlength(s[i + 1]) if len(par) == 2 else f.getlength(ch)
            xx += adv + esp * SS
    return np.asarray(im.resize((W, y1 - y0), Image.BOX), np.float32) / 255


def limpa_af(e, j, M, sig=10):
    """fundo = a*JP+b por canal, a e b de regressão local (gauss sig) fora de M"""
    w = (~M).astype(np.float32)
    G = lambda x: nd.gaussian_filter(x, sig)
    Sw = G(w) + 1e-4
    out = np.empty_like(e)
    for c in range(e.shape[0]):
        J = j[c]; E = e[c]
        mj = G(w * J) / Sw; me = G(w * E) / Sw
        vj = G(w * J * J) / Sw - mj * mj; cv = G(w * J * E) / Sw - mj * me
        a = np.where(vj > 4, np.clip(cv / (vj + 25.0), 0.6, 1.5), 1.0)
        out[c] = a * J + (me - a * mj)
    return out


def compoe(bg, g, C, s, p, sg, kk, sombra=None):
    """texto de cor C (com brilho branco sg/kk) sobre bg; opacidade p, desfoque s;
    sombra = [dx, dy, sigma, força] (preta)"""
    gs = nd.gaussian_filter(g, s) if s > 0 else g
    gw = np.clip(kk * p * nd.gaussian_filter(gs, sg), 0, 1) if kk > 0 else 0
    b = bg * (1 - gw) + BR * gw
    if sombra:
        ox, oy, ssg, sk = sombra
        sh = nd.shift(nd.gaussian_filter(gs, ssg), (oy, ox), order=1)
        sh = np.clip(sk * p * sh, 0, 1)
        b = b * (1 - sh) + np.array([16, 128, 128.], np.float32)[:, None, None] * sh
    a = p * gs
    return b * (1 - a) + np.asarray(C, np.float32)[:, None, None] * a


def faixa(src, a, b):
    """quadros a..b-1 em yuv444p (fps=30 constante: índice = pacote do OMV)"""
    p = subprocess.Popen([FF, '-v', 'error', '-i', src, '-vf', 'fps=30,trim=start_frame=%d:end_frame=%d' % (a, b),
                          '-fps_mode', 'passthrough', '-pix_fmt', 'yuv444p', '-f', 'rawvideo', '-'],
                         stdout=subprocess.PIPE, bufsize=10 ** 8)
    out = []
    sz = W * H * 3
    while True:
        x = p.stdout.read(sz)
        if len(x) < sz:
            break
        out.append(np.frombuffer(x, np.uint8).reshape(3, H, W))
    p.wait()
    return out


def faixa_y(seg):
    bs = [l['base'] for l in seg['linhas']]
    return max(0, int(min(bs) - seg.get('acima', 52))), min(H, int(max(bs) + seg.get('abaixo', 26)))


def mascaras(seg, n, y0, y1, campo):
    """soma das coberturas das linhas do segmento no quadro n (campo = 'en' ou 'pt')"""
    k = n - seg['ini']
    dx = seg['dx'][k] if 'dx' in seg else 0.0
    g = np.zeros((y1 - y0, W), np.float32)
    for l in seg['linhas']:
        if not l.get(campo):
            continue
        c = dict(seg, **l)
        x = l['x'] + dx + (l.get('pt_dx', 0) if campo == 'pt' else 0)
        g = np.maximum(g, texto(l[campo], c, x, l['base'], y0, y1))
    return g


_vis = {}


def vis_de(seg):
    arq = seg['vis_arq']
    if arq not in _vis:
        _vis[arq] = np.load(arq)['vis']
    return _vis[arq]


def quadro_pt(seg, n, e, j):
    """e, j: quadro n inteiro (3,H,W) uint8 da Steam e do JP -> quadro PT"""
    if seg.get('estilo') == 'B':
        import op00_b
        return op00_b.quadro(seg, n, e, j, vis_de(seg)[n - seg['ini']].astype(np.float32))
    y0, y1 = faixa_y(seg)
    k = n - seg['ini']
    if seg['p'][k] < 0.02:
        return e
    E = e[:, y0:y1].astype(np.float32); J = j[:, y0:y1].astype(np.float32)
    gen = mascaras(seg, n, y0, y1, 'en')
    gpt = mascaras(seg, n, y0, y1, 'pt')
    s = seg['s'][k]; p = seg['p'][k]
    sg, kk = seg['brilho']
    # região do inglês (com desfoque e brilho): dilata conforme o desfoque do quadro
    raio = int(np.ceil(5 + 2.5 * s))
    M = nd.binary_dilation(gen > 0.01, iterations=raio)
    cl = limpa_af(E, J, M, 10)
    mf = np.clip(nd.gaussian_filter(nd.binary_dilation(M, iterations=2).astype(np.float32), 1.2), 0, 1)
    bg = E * (1 - mf) + cl * mf
    out = compoe(bg, gpt, seg['cor'], s, p, sg, kk, seg.get('sombra'))
    f = e.copy()
    f[:, y0:y1] = np.clip(np.round(out), 0, 255).astype(np.uint8)
    return f


# ---------------------------------------------------------------- análise
def ajusta_quadro(E, cl, g, C, reg, sg, kk, sombra=None):
    best = None
    for s in (0, 0.5, 1, 1.5, 2, 3, 4, 5, 6, 8):
        for p in np.arange(0, 1.0001, 0.05):
            pred = compoe(cl, g, C, s, p, sg, kk, sombra)
            err = float(np.abs(E - pred)[:, reg].mean())
            if best is None or err < best[0]:
                best = (err, s, float(p))
    return best


def ncc_hp(E, g, claro=False):
    Y = E[0]
    hp = np.clip((Y - nd.gaussian_filter(Y, 4)) if claro else (nd.gaussian_filter(Y, 4) - Y), 0, None)
    hp = hp * nd.binary_dilation(g > 0.01, iterations=8)
    return float((g * hp).sum() / np.sqrt((g * g).sum() * (hp * hp).sum() + 1e-9))


def analisa(cfgp):
    cfg = json.load(open(cfgp, encoding='utf-8'))
    so = [int(x) for x in os.environ.get('SO_SEG', '').split(',') if x]
    for si, seg in enumerate(cfg['segmentos']):
        if so and si not in so:
            continue
        a, b = seg['ini'], seg['fim'] + 1
        es = faixa(cfg['steam_ogv'], a, b)
        js = faixa(cfg['jp'], a, b)
        if seg.get('estilo') == 'B':
            import op00_b
            print('seg %d (estilo B)' % si, flush=True)
            vis = op00_b.analisa(seg, es, js, log=lambda *x: print(*x, flush=True))
            seg['vis_arq'] = os.path.join(AQUI, 'analise', 'op00_vis_%d.npz' % seg['ini'])
            np.savez_compressed(seg['vis_arq'], vis=vis)
            json.dump(cfg, open(cfgp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            continue
        y0, y1 = faixa_y(seg)
        seg.pop('dx', None)
        n = len(es)
        # 1) deslize: NCC de passa-alta em quadros espaçados, ajuste linear
        pts = []
        for k in range(0, n, 4):
            E = es[k][:, y0:y1].astype(np.float32)
            best = None
            for dx in np.arange(-8, 8.01, 0.5):
                g = np.zeros((y1 - y0, W), np.float32)
                for l in seg['linhas']:
                    g = np.maximum(g, texto(l['en'], dict(seg, **l), l['x'] + dx, l['base'], y0, y1))
                c = ncc_hp(E, g, seg.get('claro', False))
                if best is None or c > best[0]:
                    best = (c, dx)
            if best[0] > 0.45:
                pts.append((k, best[1]))
        ks = np.array([t[0] for t in pts], float); ds = np.array([t[1] for t in pts], float)
        if seg.get('deslize', True) and len(pts) >= 3:
            A = np.vstack([ks, np.ones_like(ks)]).T
            v, c0 = np.linalg.lstsq(A, ds, rcond=None)[0]
        else:
            v, c0 = 0.0, float(np.median(ds)) if len(ds) else 0.0
        seg['dx'] = [float(c0 + v * k) for k in range(n)]
        print('seg %d: deslize %.4f px/quadro, dx0 %.2f (%d pontos)' % (si, v, c0, len(pts)), flush=True)
        # 2) cor: ajuste livre nos quadros mais nítidos
        sg, kk = seg['brilho']
        cores = []
        for k, _ in sorted(pts, key=lambda t: -t[1] * 0)[:: max(1, len(pts) // 6)]:
            E = es[k][:, y0:y1].astype(np.float32); J = js[k][:, y0:y1].astype(np.float32)
            g = mascaras(seg, a + k, y0, y1, 'en')
            M = nd.binary_dilation(g > 0.01, iterations=5)
            cl = limpa_af(E, J, M)
            core = nd.binary_erosion(g > 0.9)
            if core.sum() < 50:
                core = g > 0.8
            if core.sum() < 50:
                continue
            # E = cl*(1-1) + C nos pixels de núcleo (p≈1, sem desfoque) -> C ~ mediana
            cores.append(np.median(E[:, core], 1))
        if 'cor' not in seg or seg.get('cor_auto', True):
            seg['cor'] = [float(x) for x in np.median(np.array(cores), 0)]
            seg['cor_auto'] = True
        C = np.array(seg['cor'])
        print('   cor', np.round(C, 1), flush=True)
        # 3) opacidade e desfoque por quadro
        ps, ss_ = [], []
        for k in range(n):
            E = es[k][:, y0:y1].astype(np.float32); J = js[k][:, y0:y1].astype(np.float32)
            g = mascaras(seg, a + k, y0, y1, 'en')
            yy, xx = np.where(g > 0.01)
            if len(yy):
                ra, rb = max(0, yy.min() - 30), yy.max() + 31
                ca, cb = max(0, xx.min() - 40), xx.max() + 41
                E = E[:, ra:rb, ca:cb]; J = J[:, ra:rb, ca:cb]; g = g[ra:rb, ca:cb]
            M = nd.binary_dilation(g > 0.01, iterations=9)
            cl = limpa_af(E, J, M)
            reg = nd.binary_dilation(g > 0.01, iterations=7)
            err, s, p = ajusta_quadro(E, cl, g, C, reg, sg, kk, seg.get('sombra'))
            if p < 0.03:
                s = 0.0
            ps.append(p); ss_.append(float(s))
        # limpeza: patamar (p>=0.95) vira 1; desfoque e opacidade suavizados por mediana
        ps = np.array(ps); ss_ = np.array(ss_)
        ps = nd.median_filter(ps, 3, mode='nearest'); ss_ = nd.median_filter(ss_, 5, mode='nearest')
        ps[ps >= 0.95] = 1.0
        seg['p'] = [float(x) for x in ps]; seg['s'] = [float(x) for x in ss_]
        print('   p:', ' '.join('%.2f' % x for x in ps), flush=True)
        print('   s:', ' '.join('%g' % x for x in ss_), flush=True)
    json.dump(cfg, open(cfgp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def previa(cfgp, ns, saida_dir):
    cfg = json.load(open(cfgp, encoding='utf-8'))
    for n in ns:
        seg = next(s for s in cfg['segmentos'] if s['ini'] <= n <= s['fim'])
        e = faixa(cfg['steam_ogv'], n, n + 1)[0]
        j = faixa(cfg['jp'], n, n + 1)[0]
        f = quadro_pt(seg, n, e, j)
        if seg.get('estilo') == 'B':
            import op00_b
            y0, y1 = op00_b.faixa_y(seg)
        else:
            y0, y1 = faixa_y(seg)
        def rgb(y):
            Y = y[0].astype(float); U = y[1].astype(float) - 128; V = y[2].astype(float) - 128
            return np.clip(np.dstack([Y + 1.402 * V, Y - 0.344 * U - 0.714 * V, Y + 1.772 * U]), 0, 255).astype(np.uint8)
        yy0, yy1 = max(0, y0 - 40), min(H, y1 + 20)
        Image.fromarray(np.vstack([rgb(e[:, yy0:yy1]), rgb(f[:, yy0:yy1])])).save(
            os.path.join(saida_dir, 'previa_%d.png' % n))


# ---------------------------------------------------------------- gravação
def mini_ogg(pacotes_hdr, pacotes, serial):
    idp = pacotes_hdr[0]
    kfg = ((idp[40] << 8 | idp[41]) >> 5) & 31
    og, *_ = omv.monta_ogg(list(pacotes_hdr) + list(pacotes), serial, kfg)
    return og


def trabalha(arg):
    (a, b, hdr, pacs, serial, cfgp, q, tmp) = arg
    cfg = json.load(open(cfgp, encoding='utf-8'))
    segs = cfg['segmentos']
    ent = os.path.join(tmp, 'in_%06d.ogv' % a)
    sai = os.path.join(tmp, 'out_%06d.ogv' % a)
    open(ent, 'wb').write(mini_ogg(hdr, pacs, serial))
    n = b - a + 1
    jps = faixa(cfg['jp'], a, b + 1)
    assert len(jps) == n, ('JP curto', a, len(jps), n)
    dec = subprocess.Popen([FF, '-v', 'error', '-i', ent, '-fps_mode', 'passthrough',
                            '-f', 'rawvideo', '-pix_fmt', 'yuv444p', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv444p',
                            '-s', '%dx%d' % (W, H), '-r', '30', '-i', '-',
                            '-c:v', 'libtheora', '-q:v', str(q), '-g', '16', '-threads', '1',
                            '-fps_mode', 'passthrough', sai], stdin=subprocess.PIPE)
    sz = W * H * 3
    fr = None
    for k in range(n):
        if len(pacs[k]) == 0:
            assert fr is not None
            base = base_ant
        else:
            buf = dec.stdout.read(sz)
            assert len(buf) == sz, ('decodificação curta', a, k)
            base = np.frombuffer(buf, np.uint8).reshape(3, H, W)
        base_ant = base
        fr = base
        for seg in segs:
            if seg['ini'] <= a + k <= seg['fim']:
                fr = quadro_pt(seg, a + k, fr, jps[k])
        enc.stdin.write(np.ascontiguousarray(fr).tobytes())
    extra = dec.stdout.read()
    dec.wait(); enc.stdin.close(); enc.wait()
    assert not extra, ('sobrou quadro', a, len(extra))
    cod = omv.pacotes_ogg(open(sai, 'rb').read())[3:]
    assert len(cod) == n, ('contagem', a, len(cod), n)
    assert len(cod[0]) and not (cod[0][0] & 0x40), 'primeiro quadro não é chave'
    os.remove(ent); os.remove(sai)
    return a, cod


def grava(cfgp, saida, q, proc, max_gops=6):
    cfg = json.load(open(cfgp, encoding='utf-8'))
    t0 = time.time()
    d = open(cfg['original'], 'rb').read()
    h, pages, frames, og = omv.le_omv(d)
    serial = omv.paginas_ogg(og[:200])[0][2]
    pk = omv.pacotes_ogg(og)
    hdr, dados = pk[:3], pk[3:]
    N = len(dados)
    ativo = [any(s['ini'] <= n <= s['fim'] for s in cfg['segmentos']) for n in range(N)]
    kfs = [n for n in range(N) if len(dados[n]) and not (dados[n][0] & 0x40)] + [N]
    gops = [(kfs[i], kfs[i + 1] - 1) for i in range(len(kfs) - 1)]
    precisa = [g for g in gops if any(ativo[n] for n in range(g[0], g[1] + 1))]
    pedacos = []
    for g in precisa:
        if pedacos and pedacos[-1][1] + 1 == g[0] and \
                sum(1 for x in precisa if pedacos[-1][0] <= x[0] <= pedacos[-1][1]) < max_gops:
            pedacos[-1] = (pedacos[-1][0], g[1])
        else:
            pedacos.append(g)
    nq = sum(b - a + 1 for a, b in pedacos)
    print('quadros %d, regravar %d (%.0f%%) em %d pedaços' % (N, nq, 100. * nq / N, len(pedacos)), flush=True)
    tmp = tempfile.mkdtemp(prefix='op00_')
    tarefas = [(a, b, hdr, dados[a:b + 1], serial, os.path.abspath(cfgp), q, tmp) for a, b in pedacos]
    novos = {}
    with Pool(proc) as pool:
        for k, (a, pkts) in enumerate(pool.imap_unordered(trabalha, tarefas)):
            novos[a] = pkts
            print('  %d/%d' % (k + 1, len(tarefas)), flush=True)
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
    ap.add_argument('config')
    ap.add_argument('resto', nargs='*')
    ap.add_argument('--q', type=int, default=9)
    ap.add_argument('--proc', type=int, default=7)
    ap.add_argument('--dir', default='.')
    a = ap.parse_args()
    if a.acao == 'analisa':
        analisa(a.config)
    elif a.acao == 'previa':
        previa(a.config, [int(x) for x in a.resto], a.dir)
    elif a.acao == 'grava':
        grava(a.config, a.resto[0], a.q, a.proc)
