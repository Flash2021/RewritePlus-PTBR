import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
_os.chdir(RAIZ)  # os caminhos dos .json de videos/letras são relativos à raiz do repositório
"""Troca a linha em inglês dos vídeos de letra (kfx) pela tradução em PT-BR.

Só os blocos (GOPs) em que a linha aparece são regravados; o resto do vídeo
é copiado byte a byte do original. Os blocos são regravados em paralelo.

Uso: python kfx_pt.py config.json saida.omv [--q 9] [--proc 8]
"""
import json, os, sys, struct, subprocess, tempfile, time, argparse
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import omv

FF = os.environ.get('FFMPEG', 'ffmpeg')
SS = 8  # superamostragem do desenho
CHAVES = ('fonte', 'tamanho', 'peso', 'espaco', 'borda', 'base', 'centro', 'bases2', 'alinha', 'x', 'negrito', 'escala_x', 'brilho', 'halo')


def _desenha_uma(txt, cfg, base):
    ft = ImageFont.truetype(cfg['fonte'], cfg['tamanho'] * SS)
    if cfg.get('peso'):
        ft.set_variation_by_axes([cfg['peso']])
    W, H = 1280 * SS, 120 * SS
    g = Image.new('L', (W, H), 0)
    o = Image.new('L', (W, H), 0)
    dg, do = ImageDraw.Draw(g), ImageDraw.Draw(o)
    nb = int(round(cfg.get('negrito', 0) * SS))   # negrito artificial (traço no preenchimento)
    sw = int(round(cfg['borda'] * SS)) + nb
    y = base * SS
    tr = cfg.get('espaco', 0) * SS
    if tr:
        pos = [dg.textlength(txt[:i], font=ft) + tr * i for i in range(len(txt))]
        tw = dg.textlength(txt, font=ft) + tr * (len(txt) - 1)
        x = 640 * SS - tw / 2
        for ch, p in zip(txt, pos):
            dg.text((x + p, y), ch, font=ft, fill=255, anchor='ls', stroke_width=nb, stroke_fill=255)
            do.text((x + p, y), ch, font=ft, fill=255, anchor='ls', stroke_width=sw, stroke_fill=255)
    else:
        tw = dg.textlength(txt, font=ft)
        x = 640 * SS - tw / 2
        dg.text((x, y), txt, font=ft, fill=255, anchor='ls', stroke_width=nb, stroke_fill=255)
        do.text((x, y), txt, font=ft, fill=255, anchor='ls', stroke_width=sw, stroke_fill=255)
    sx = cfg.get('escala_x', 1.0)   # esticamento horizontal (\\fscx do legendador original)
    if sx != 1.0:
        nw = int(round(W * sx))
        c0 = (nw - W) // 2
        g = g.resize((nw, H), Image.BICUBIC)
        o = o.resize((nw, H), Image.BICUBIC)
        if c0 >= 0:
            g = g.crop((c0, 0, c0 + W, H)); o = o.crop((c0, 0, c0 + W, H))
        else:
            g2 = Image.new('L', (W, H), 0); g2.paste(g, (-c0, 0)); g = g2
            o2 = Image.new('L', (W, H), 0); o2.paste(o, (-c0, 0)); o = o2
    g = np.array(g.resize((1280, 120), Image.BOX), np.float32) / 255.
    o = np.array(o.resize((1280, 120), Image.BOX), np.float32) / 255.
    o = np.maximum(o, g)
    # posiciona pela caixa do contorno, como no original:
    # alinha 'centro' (padrão) usa cfg['centro']; 'esq'/'dir' usam cfg['x'] (borda da caixa)
    xs = np.where(o.max(0) > 0.5)[0]
    al = cfg.get('alinha', 'centro')
    if al == 'esq':
        dx = int(round(cfg['x'] - xs.min()))
    elif al == 'dir':
        dx = int(round(cfg['x'] - xs.max()))
    else:
        dx = int(round(cfg['centro'] - (xs.min() + xs.max()) / 2))
    if dx:
        g = np.roll(g, dx, 1)
        o = np.roll(o, dx, 1)
    return g, o


def desenha_linha(txt, cfg):
    """Devolve (g, o): cobertura do preenchimento e do contorno (120 x 1280).
    Opcionais em cfg (ou por linha): peso (eixo wght), espaco (px extras entre letras),
    alinha/x. Texto com " / " = duas linhas, nas bases de cfg['bases2']."""
    partes = [p.strip() for p in txt.split(' / ')]
    if len(partes) == 1:
        return _desenha_uma(txt, cfg, cfg['base'])
    bases = cfg['bases2']
    assert len(partes) == len(bases), ('linhas x bases', txt)
    g = np.zeros((120, 1280), np.float32)
    o = np.zeros((120, 1280), np.float32)
    for p, bs in zip(partes, bases):
        g1, o1 = _desenha_uma(p, cfg, bs)
        g = np.maximum(g, g1)
        o = np.maximum(o, o1)
    return g, o


def camadas(cfg):
    """Por linha: (cor 3x120x1280 float, o). modelo 'pre' (op00): cor pré-multiplicada pelo
    contorno; modelo 'reto' (op01): cor chapada (preenchimento sobre contorno) onde há contorno."""
    out = []
    for ln in cfg['linhas']:
        c2 = dict(cfg); c2.update({k: v for k, v in ln.items() if k in CHAVES})
        g, o = desenha_linha(ln['pt'], c2)
        if c2.get('brilho'):
            # contorno esfumado (brilho): máscara = k * gauss(contorno, sigma)
            from scipy import ndimage as nd
            sg, kb = c2['brilho']
            o = np.maximum(np.clip(kb * nd.gaussian_filter(o, sg), 0, 1), g)
        fill = np.array(ln['preench'], np.float32)[:, None, None]
        ring = np.array(ln['contorno'], np.float32)[:, None, None]
        if cfg.get('modelo') == 'reto':
            gg = np.where(o > 0, g / np.maximum(o, 1e-6), 0)
            area = o > 0.004
            area = area | np.roll(area, 1, 0) | np.roll(area, -1, 0) | np.roll(area, 1, 1) | np.roll(area, -1, 1)
            cor = (fill * gg[None] + ring * (1 - gg)[None]) * area[None]
            if c2.get('halo'):
                # brilho largo de outra cor por trás do contorno: [sigma, amp, [cor]]
                from scipy import ndimage as nd
                sh, ah, ch = c2['halo']
                gl = np.clip(ah * nd.gaussian_filter(o, sh), 0, 1)
                a = o + gl * (1 - o)
                hc = np.array(ch, np.float32)[:, None, None]
                cor = np.where(a[None] > 1e-4, (cor * o[None] + hc * (gl * (1 - o))[None]) / np.maximum(a, 1e-4)[None], hc)
                o = a
        else:
            cor = fill * g[None] + ring * (o - g)[None]
        out.append((cor, o))
    return out


def compoe(lay, ativos, modelo):
    """Junta as linhas visíveis num quadro: devolve (cor uint8, máscara uint8)."""
    if len(ativos) == 1:
        i, f = ativos[0]
        cor, o = lay[i]
        return np.clip(np.round(cor), 0, 255).astype(np.uint8), np.clip(np.round(255. * o * f), 0, 255).astype(np.uint8)
    # sobreposição (troca cruzada): a de cima por cima da de baixo
    a = np.zeros((120, 1280), np.float32)
    acc = np.zeros((3, 120, 1280), np.float32)
    for i, f in ativos:
        cor, o = lay[i]
        al = o * f
        if modelo == 'reto':
            acc = acc * (1 - al)[None] + cor * al[None]
        else:
            acc = acc * (1 - al)[None] + cor * f
        a = a * (1 - al) + al
    if modelo == 'reto':
        acc = np.where(a[None] > 1e-4, acc / np.maximum(a, 1e-4)[None], 0)
    return np.clip(np.round(acc), 0, 255).astype(np.uint8), np.clip(np.round(255. * a), 0, 255).astype(np.uint8)


def mini_ogg(pacotes_hdr, pacotes, serial):
    idp = pacotes_hdr[0]
    kfg = ((idp[40] << 8 | idp[41]) >> 5) & 31
    og, *_ = omv.monta_ogg(list(pacotes_hdr) + list(pacotes), serial, kfg)
    return og


def trabalha(arg):
    (a, b, hdr, pacs, serial, W, H, cfgp, fades, q, tmp) = arg
    cfg = json.load(open(cfgp, encoding='utf-8'))
    deriva = cfg.get('modelo') == 'deriva'
    if deriva:
        import kfx_deriva
        lay = {}
        for i in sorted({i for fa in fades if fa for i, _ in fa}):
            ln = cfg['linhas'][i]
            c2 = dict(cfg); c2.update({k: v for k, v in ln.items() if k in CHAVES})
            ce = dict(c2, centro=c2['centro'] + ln.get('en_dx', 0), base=c2['base'] + ln.get('en_dy', 0))
            ge, oe = desenha_linha(ln['en'], ce)
            gp, op = desenha_linha(ln['pt'], ce)
            lay[i] = kfx_deriva.Linha(ge, oe, gp, op)
    else:
        lay = camadas(cfg)
    ent = os.path.join(tmp, 'in_%06d.ogv' % a)
    sai = os.path.join(tmp, 'out_%06d.ogv' % a)
    open(ent, 'wb').write(mini_ogg(hdr, pacs, serial))
    n = b - a + 1
    dec = subprocess.Popen([FF, '-v', 'error', '-i', ent, '-fps_mode', 'passthrough',
                            '-f', 'rawvideo', '-pix_fmt', 'yuv444p', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv444p',
                            '-s', '%dx%d' % (W, H), '-r', cfg.get('fps', '30'), '-i', '-',
                            '-c:v', 'libtheora', '-q:v', str(q), '-g', '16', '-threads', '1',
                            '-fps_mode', 'passthrough', sai],
                           stdin=subprocess.PIPE)
    sz = W * H * 3
    cy0, my0 = cfg['linha_cor'], cfg['linha_mascara']
    vazio = []   # True = quadro repetido (pacote vazio) mantido como no original
    fr = None
    for k in range(n):
        if len(pacs[k]) == 0:
            # quadro repetido (pacote vazio): repete a imagem anterior. É codificado
            # de verdade, para a distância entre quadros-chave não passar de 15
            assert fr is not None
            base = base_ant
        else:
            buf = dec.stdout.read(sz)
            assert len(buf) == sz, ('decodificação curta', a, k)
            base = np.frombuffer(buf, np.uint8).reshape(3, H, W)
        base_ant = base
        fr = base.copy()
        fa = fades[k]
        if fa and deriva:
            i = max(fa, key=lambda t: t[1])[0]
            cor, m = lay[i].quadro(base[:, cy0:cy0 + 120, :1280], base[2, my0:my0 + 120, :1280])
            fr[:, cy0:cy0 + 120, :1280] = cor
            fr[0, my0:my0 + 120, :1280] = 0
            fr[1, my0:my0 + 120, :1280] = 0
            fr[2, my0:my0 + 120, :1280] = m
        elif fa:
            cor, m = compoe(lay, fa, cfg.get('modelo'))
            fr[:, cy0:cy0 + 120, :1280] = cor
            fr[0, my0:my0 + 120, :1280] = 0
            fr[1, my0:my0 + 120, :1280] = 0
            fr[2, my0:my0 + 120, :1280] = m
        enc.stdin.write(fr.tobytes())
        vazio.append(False)
    extra = dec.stdout.read()
    dec.wait()
    enc.stdin.close()
    enc.wait()
    assert not extra, ('sobrou quadro na decodificação', a, len(extra))
    cod = omv.pacotes_ogg(open(sai, 'rb').read())[3:]
    assert len(cod) == vazio.count(False), ('contagem de quadros', a, len(cod), vazio.count(False))
    it = iter(cod)
    novos = [b'' if v else next(it) for v in vazio]
    assert len(novos[0]) and not (novos[0][0] & 0x40), 'primeiro quadro não é chave'
    os.remove(ent)
    os.remove(sai)
    return a, novos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('config')
    ap.add_argument('saida')
    ap.add_argument('--q', type=int, default=9)
    ap.add_argument('--proc', type=int, default=max(1, (os.cpu_count() or 2) - 2))
    ap.add_argument('--gops', type=int, default=6, help='GOPs por pedaço')
    args = ap.parse_args()
    cfg = json.load(open(args.config, encoding='utf-8'))
    t0 = time.time()
    d = open(cfg['original'], 'rb').read()
    h, pages, frames, og = omv.le_omv(d)
    serial = omv.paginas_ogg(og[:200])[0][2]
    pk = omv.pacotes_ogg(og)
    hdr, dados = pk[:3], pk[3:]
    W = int.from_bytes(hdr[0][14:17], 'big')
    H = int.from_bytes(hdr[0][17:20], 'big')
    N = len(dados)
    fades = np.load(cfg['fades'])  # N x linhas
    ativo = [None] * N
    if cfg.get('modelo') == 'deriva':
        # cada quadro é derivado do original: vale o intervalo inteiro de cada linha
        fades = np.zeros_like(fades)
        for i, ln in enumerate(cfg['linhas']):
            fades[ln['ini']:ln['fim'] + 1, i] = np.maximum(fades[ln['ini']:ln['fim'] + 1, i], 0.5)
            fades[ln['patamar'][0]:ln['patamar'][1] + 1, i] = 1.0
    for n in range(N):
        row = fades[n]
        at = []
        for i in np.argsort(-row):
            if row[i] > 0.02:
                f = float(min(1.0, row[i]))
                if f > 0.95:
                    f = 1.0
                at.append((int(i), f))
        if at:
            # a que está saindo fica por baixo (a de índice menor)
            ativo[n] = sorted(at)
    kfs = [n for n in range(N) if len(dados[n]) and not (dados[n][0] & 0x40)]
    kfs.append(N)
    gops = [(kfs[j], kfs[j + 1] - 1) for j in range(len(kfs) - 1)]
    precisa = [g for g in gops if any(ativo[n] for n in range(g[0], g[1] + 1))]
    # agrupa GOPs contíguos em pedaços
    pedacos = []
    for g in precisa:
        if pedacos and pedacos[-1][1] + 1 == g[0] and \
                sum(1 for x in precisa if pedacos[-1][0] <= x[0] <= pedacos[-1][1]) < args.gops:
            pedacos[-1] = (pedacos[-1][0], g[1])
        else:
            pedacos.append(g)
    nq = sum(b - a + 1 for a, b in pedacos)
    print('quadros %d, regravar %d (%.0f%%) em %d pedaços, %d processos, q=%d' %
          (N, nq, 100. * nq / N, len(pedacos), args.proc, args.q), flush=True)
    tmp = tempfile.mkdtemp(prefix='kfx_')
    tarefas = [(a, b, hdr, dados[a:b + 1], serial, W, H, os.path.abspath(args.config),
                ativo[a:b + 1], args.q, tmp) for a, b in pedacos]
    novos = {}
    with Pool(args.proc) as pool:
        for k, (a, pkts) in enumerate(pool.imap_unordered(trabalha, tarefas)):
            novos[a] = pkts
            print('  %d/%d' % (k + 1, len(tarefas)), flush=True)
    saida = list(dados)
    for a, b in pedacos:
        saida[a:b + 1] = novos[a]
    res = omv.grava_omv(h, serial, list(hdr) + saida, frames[0][3] & ~1, [x[3] for x in frames])
    open(args.saida, 'wb').write(res)
    os.rmdir(tmp)
    print('pronto em %.1f s: %s (%d bytes, original %d)' % (time.time() - t0, args.saida, len(res), len(d)))


if __name__ == '__main__':
    main()
