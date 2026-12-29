import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Interface em inglês no próprio JP (menus/botões): ajuste em camadas (ui_fit) por estilo; geometria do quadro de referência, cores por quadro
import ui_base as U, ui_fit as F, texto, numpy as np, folha, sys, itertools, hashlib, os
from PIL import Image
OUT = (RAIZ + r'/imagens/pt/'); ZOOM = (RAIZ + '/imagens/zoom/')
def arr(q): return np.asarray(q.convert('RGBA')).astype(np.float32)
# ---------- fundos ----------
def fundo_zero(O, zona): return np.zeros_like(O)
def fundo_interp(O, zona):
    """zona=(x0,x1,y0,y1): cada linha interpolada entre as colunas x0-1 e x1 (fora do texto)"""
    x0, x1, y0, y1 = zona; T = O.copy(); H, W = O.shape[:2]
    a = O[y0:y1, max(0, x0 - 1)]; b = O[y0:y1, min(W - 1, x1)]
    t = (np.arange(x0, x1) - (x0 - 1)) / max(1, (x1 - (x0 - 1)))
    T[y0:y1, x0:x1] = a[:, None] * (1 - t[None, :, None]) + b[:, None] * t[None, :, None]
    return T
def fundo_col(O, zona):
    x0, x1, y0, y1, c = zona; T = O.copy(); T[y0:y1, x0:x1] = O[y0:y1, c:c + 1]; return T
import cv2
def fundo_inpaint(O, mask, r=3):
    m = (texto.dilata(mask.astype(np.float32), r) > 0.3).astype(np.uint8) * 255
    pm = O[..., :3] * O[..., 3:] / 255
    rgb = cv2.inpaint(np.clip(pm, 0, 255).astype(np.uint8), m, 4, cv2.INPAINT_TELEA).astype(np.float32)
    al = cv2.inpaint(O[..., 3].astype(np.uint8), m, 4, cv2.INPAINT_TELEA).astype(np.float32)
    T = O.copy(); sel = m > 0
    T[..., 3][sel] = al[sel]; T[..., :3][sel] = (rgb[sel] * 255 / np.maximum(al[sel][:, None], 1))
    return np.clip(T, 0, 255)
_SESS = [None]
def fundo_lama(O, mask, r=3):
    import onnxruntime as ort
    if _SESS[0] is None:
        so = ort.SessionOptions(); so.intra_op_num_threads = 6
        _SESS[0] = ort.InferenceSession((RAIZ + r'/videos/modelos_lama/lama_fp32.onnx'), so, providers=['CPUExecutionProvider'])
    m = texto.dilata(mask.astype(np.float32), r) > 0.3
    H, W = m.shape
    pm = O[..., :3] * O[..., 3:] / 255   # pré-multiplicado (sobre preto): vale também para fundo semitransparente
    rgb = Image.fromarray(np.clip(pm, 0, 255).astype(np.uint8)).resize((512, 512), Image.BICUBIC)
    mk = Image.fromarray(m.astype(np.uint8) * 255).resize((512, 512), Image.NEAREST)
    im = (np.asarray(rgb).transpose(2, 0, 1)[None] / 255.0).astype(np.float32)
    mm = (np.asarray(mk)[None, None] > 127).astype(np.float32)
    out = _SESS[0].run(None, {'image': im, 'mask': mm})[0][0].transpose(1, 2, 0)
    if out.max() <= 1.5: out = out * 255
    back = np.asarray(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)).astype(np.float32)
    al = cv2.inpaint(O[..., 3].astype(np.uint8), m.astype(np.uint8) * 255, 4, cv2.INPAINT_TELEA).astype(np.float32)
    T = O.copy(); T[..., 3][m] = al[m]
    T[..., :3][m] = np.clip(back[m] * 255 / np.maximum(al[m][:, None], 1), 0, 255)
    return T
GRUPO = {}
def prepara_grupo(nomes, S_raw, dil=2, comum=0.6):
    """Botões do mesmo molde: o fundo limpo é a mediana dos botões onde não há texto; o brilho comum a todos não é letra."""
    Qs = {n: U.quadros(n) for n in nomes}
    por = {}
    for n, Q in Qs.items():
        for i, (r, q) in enumerate(Q):
            if q is not None: por.setdefault((q.size, i), []).append(n)
    for (sz, i), ns in por.items():
        Os = np.stack([arr(Qs[n][i][1]) for n in ns]); R = np.stack([S_raw(O) for O in Os])
        com = R.mean(0) >= comum if len(ns) >= 3 else np.zeros(R.shape[1:], bool)
        Ss = R & ~com[None]
        Md = np.stack([texto.dilata(S.astype(np.float32), dil) > 0.3 for S in Ss])
        for k, n in enumerate(ns):
            T = Os[k].copy(); outros = [j for j in range(len(ns)) if j != k]
            if outros:
                V = Os[outros]; ok = ~Md[outros]
                cnt = ok.sum(0); Vm = np.where(ok[..., None], V, np.nan)
                med = np.nanmedian(Vm, 0) if True else None
                sel = Md[k] & (cnt > 0)
                T[sel] = med[sel]
                rest = Md[k] & (cnt == 0)
            else: rest = Md[k]
            if rest.any(): T = np.where(rest[..., None], fundo_inpaint(T, rest, 1), T)
            GRUPO[(n, i)] = (T, Ss[k])
def prepara_grupo_med(nomes, thr=45, it=3):
    """Fundo = mediana robusta entre botões do mesmo molde (o texto de cada um fica fora); S = o que difere do fundo."""
    Qs = {n: U.quadros(n) for n in nomes}; por = {}
    for n, Q in Qs.items():
        for i, (r, q) in enumerate(Q):
            if q is not None: por.setdefault((q.size, i), []).append(n)
    for (sz, i), ns in por.items():
        Os = np.stack([arr(Qs[n][i][1]) for n in ns])
        if len(ns) < 3:
            for n in ns: GRUPO.pop((n, i), None)
            continue
        ok = np.ones(Os.shape[:3], bool)
        for _ in range(it):
            med = np.nanmedian(np.where(ok[..., None], Os, np.nan), 0)
            med = np.where(np.isnan(med), np.median(Os, 0), med)
            D = np.abs(Os - med[None]).max(-1)
            ok = ~np.stack([texto.dilata((d > thr).astype(np.float32), 1) > 0.3 for d in D])
        for k, n in enumerate(ns):
            GRUPO[(n, i)] = (med.copy(), D[k] > thr)
def linha_interp(O, m):
    T = O.copy(); H, W = m.shape
    for y in range(H):
        xs = np.where(~m[y])[0]
        if len(xs) < 2 or m[y].sum() == 0: continue
        for c in range(4): T[y, :, c] = np.where(m[y], np.interp(np.arange(W), xs, O[y, xs, c]), O[y, :, c])
    return T
def prepara_grupo_ref(nomes, S_raw, ref=0, dil=3, comum=0.6, zona_comum=None):
    """Máscara do texto tirada do quadro de referência (escuro) de cada botão, valendo para todos os estados;
    fundo de cada estado = mediana dos outros botões onde eles não têm texto; resto por interpolação na linha."""
    Qs = {n: U.quadros(n) for n in nomes}
    R0 = {n: S_raw(arr(Q[ref][1])) for n, Q in Qs.items()}
    por_sz = {}
    for n, Q in Qs.items(): por_sz.setdefault(Q[ref][1].size, []).append(n)
    for sz, ns in por_sz.items():
        com = np.mean([R0[n] for n in ns], 0) >= comum
        if zona_comum is not None:
            zc = np.zeros_like(com); zc[zona_comum[2]:zona_comum[3], zona_comum[0]:zona_comum[1]] = True; com &= zc
        com = texto.dilata(com.astype(np.float32), 1) > 0.3
        for n in ns: R0[n] = R0[n] & ~com
    MK = {n: texto.dilata(R0[n].astype(np.float32), dil) > 0.2 for n in Qs}
    por = {}
    for n, Q in Qs.items():
        for i, (r, q) in enumerate(Q):
            if q is not None and q.size == Q[ref][1].size: por.setdefault((q.size, i), []).append(n)
    for (sz, i), ns in por.items():
        Os = {n: arr(Qs[n][i][1]) for n in ns}
        for n in ns:
            outros = [k for k in ns if k != n]
            T = Os[n].copy()
            if outros:
                V = np.stack([Os[k] for k in outros]); ok = ~np.stack([MK[k] for k in outros])
                med = np.nanmedian(np.where(ok[..., None], V, np.nan), 0)
                sel = MK[n] & ok.any(0); T[sel] = med[sel]
                rest = MK[n] & ~ok.any(0)
            else: rest = MK[n]
            if rest.any(): T = linha_interp(T, rest)
            GRUPO[(n, i)] = (T, R0[n])
def prepara_grupo_sim(nomes, S_raw, ref=0, dil=3, comum=0.6, zona_comum=None, tol=4.0, perto=3):
    """Como prepara_grupo_ref, mas os doadores do fundo são os quadros (de qualquer índice) dos outros botões cujo fundo
    é igual a este fora das letras: os botões não têm os estados nos mesmos índices (ex.: Tweet tem o verde-água em 4-6).
    A máscara de cada quadro também pega as letras brancas dele perto da máscara de referência (quadro apertado desloca)."""
    Qs = {n: U.quadros(n) for n in nomes}
    R0 = {n: S_raw(arr(Q[ref][1])) for n, Q in Qs.items()}
    por_sz = {}
    for n, Q in Qs.items(): por_sz.setdefault(Q[ref][1].size, []).append(n)
    for sz, ns in por_sz.items():
        com = np.mean([R0[n] for n in ns], 0) >= comum
        if zona_comum is not None:
            zc = np.zeros_like(com); zc[zona_comum[2]:zona_comum[3], zona_comum[0]:zona_comum[1]] = True; com &= zc
        com = texto.dilata(com.astype(np.float32), 1) > 0.3
        for n in ns: R0[n] = R0[n] & ~com
    FR = {}
    for n, Q in Qs.items():
        perto_m = texto.dilata(R0[n].astype(np.float32), perto) > 0.2
        for i, (r, q) in enumerate(Q):
            if q is None or q.size != Q[ref][1].size: continue
            O = arr(q); Si = (S_raw(O) & perto_m) | R0[n]
            FR[(n, i)] = (O, texto.dilata(Si.astype(np.float32), dil) > 0.2)
    for (n, i), (O, M) in FR.items():
        don = []; vis = set()
        for (k, j), (O2, M2) in FR.items():
            if k == n or O2.shape != O.shape: continue
            h = O2.tobytes()
            if h in vis: continue
            livre = ~M & ~M2
            if livre.sum() < 50: continue
            d = float(np.abs(O[livre] - O2[livre]).mean())
            if d < tol: don.append((O2, M2)); vis.add(h)
        T = O.copy()
        if don:
            V = np.stack([d[0] for d in don]); ok = ~np.stack([d[1] for d in don])
            med = np.nanmedian(np.where(ok[..., None], V, np.nan), 0)
            sel = M & ok.any(0); T[sel] = med[sel]; rest = M & ~ok.any(0)
        else: rest = M
        if rest.any(): T = linha_interp(T, rest)
        GRUPO[(n, i)] = (T, R0[n])
        print('  fundo', n, i, 'doadores', len(don), 'resto', int(rest.sum()), flush=True)
FUNDOS = {'zero': fundo_zero, 'interp': fundo_interp, 'col': fundo_col}
# ---------- máscara do texto (letra + contorno) ----------
def S_dif(O, Tm, thr=60, mn=None):
    D = np.abs(O[..., :3] * O[..., 3:] / 255 - Tm[..., :3] * Tm[..., 3:] / 255).max(-1) + np.abs(O[..., 3] - Tm[..., 3])
    S = D > thr
    return S
def faz(n, en, pt, fundo='zero', zona=None, thr=60, fontes=('georgiab',), ref=0, alinha='centro', S_fn=None, quadros=None, ros=(0, 1, 1.5, 2, 2.5, 3),
        larg=None, co_pct=None, ri=0, margem=None, desl=1, ro_render=None, extra=None, rows=None, halo2=True, tams=None, sxs=None, trks=None, geo=None, pt_por_quadro=None, grad=False, S_limpo=None, crop=None):
    Q = U.quadros(n); qs = quadros if quadros is not None else range(len(Q))
    if crop: Qfull = Q; Q = [(k, q.convert('RGBA').crop(crop) if q is not None else None) for k, q in Q]
    def grava(im, i):
        if crop:
            full = Qfull[i][1].convert('RGBA').copy(); full.paste(im, crop[:2]); full.save(OUT + '%s__%d.png' % (n, i))
        else: im.save(OUT + '%s__%d.png' % (n, i))
    def limpo(O, i=ref):
        if fundo == 'grupo':
            if (n, i) in GRUPO: return GRUPO[(n, i)][0]
            return fundo_inpaint(O, S_fn(O, None), 2)
        if fundo == 'inpaint': return fundo_inpaint(O, S_fn(O, None), zona or 3)
        if fundo == 'lama': return fundo_lama(O, S_limpo if S_limpo is not None else S_fn(O, None), zona or 3)
        if callable(fundo): return fundo(O, i)
        return FUNDOS[fundo](O, zona)
    O = arr(Q[ref][1]); Tm = limpo(O)
    S = GRUPO[(n, ref)][1] if fundo == 'grupo' else (S_fn(O, Tm) if S_fn else S_dif(O, Tm, thr))
    kw = {}
    if sxs is not None: kw['sxs'] = sxs
    if trks is not None: kw['trks'] = trks
    p0 = geo or F.geo_fit(S, en, fontes, alinha, ros=ros, tams=tams, **kw)
    ros_r = ro_render if isinstance(ro_render, tuple) else (ro_render,)
    if ro_render is not None: p0['ro'] = ros_r[0]
    print(n, 'geo', p0['fn'], p0['tam'], round(float(p0['sx']), 2), p0['trk'], p0['ro'], 'iou', round(float(p0['iou']), 3), flush=True)
    feitos = {}
    for i in qs:
        q = Q[i][1]
        if q is None: continue
        h = hashlib.md5(q.tobytes()).hexdigest()
        if h in feitos: grava(feitos[h], i); continue
        O = arr(q); Tm = limpo(O, i)
        best = None
        pcts = co_pct if isinstance(co_pct, tuple) else (co_pct,)
        for (ddx, ddy), cp, rr in itertools.product(itertools.product(range(-desl, desl + 1), range(-desl, desl + 1)), pcts, ros_r):
            p = {k: v for k, v in p0.items() if k in ('fn', 'tam', 'sx', 'trk', 'ro', 'base', 'cx', 'x0', 'x1', 'alinha')}
            p['cx'] += ddx; p['x0'] += ddx; p['x1'] += ddx; p['base'] += ddy; p['halo2'] = halo2
            if rr is not None: p['ro'] = rr
            if extra: p.update(extra)
            if cp: p['co_max'] = True; p['co_pct'] = cp
            if ri: p['ri'] = ri
            if margem is not None: p['margem'] = margem
            p = F.cores(O, Tm, en, p, grad=grad)
            if best is None or p['err'] < best['err']: best = p
        p = best
        txt = pt_por_quadro.get(i, pt) if pt_por_quadro else pt
        R, s2 = F.desenha(Tm, txt, p, larg)
        im = F.img(R); grava(im, i); feitos[h] = im
        print('  ', i, 'err', round(p['err'], 1), 'sx/tam', s2, flush=True)
        if rows is not None: rows.append([q, F.img(F.camadas(Tm, p['Z_en'], p)), im])
    return p0
def S_rowmed(O, Tm=None, thr=45, borda=3, x0=0, x1=None):
    fora = np.pad(O[..., 3] < 200, 1, constant_values=True)
    inter = ~(texto.dilata(fora.astype(np.float32), borda)[1:-1, 1:-1] > 0.3)
    H, W = inter.shape; x1 = x1 or W; S = np.zeros((H, W), bool)
    for y in range(H):
        xs = np.where(inter[y, x0:x1])[0] + x0
        if len(xs) < 5: continue
        med = np.median(O[y, xs, :3], 0); d = np.abs(O[y, :, :3] - med).max(-1)
        S[y] = (d > thr) & inter[y]
    S[:, :x0] = False; S[:, x1:] = False
    return S
from scipy import ndimage
def S_contorno(O, Tm=None, thr=170, larg_max=0.45, borda=3, cheio=True):
    """letra = contorno claro + o miolo que ele cerca; tira linhas largas (bisel) e o que encosta na borda"""
    lum = O[..., :3].mean(-1); L = (lum > thr) & (O[..., 3] > 150)
    fora = np.pad(O[..., 3] < 100, 1, constant_values=True)
    L &= ~(texto.dilata(fora.astype(np.float32), borda)[1:-1, 1:-1] > 0.3)
    lab, n = ndimage.label(L); H, W = L.shape
    for k, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None: continue
        h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if (w > W * larg_max and h < H * 0.3) or h <= 3: L[lab == k] = False
    return ndimage.binary_fill_holes(L) if cheio else L
def S_alfa(O, Tm=None, thr=200): return O[..., 3] > thr
def S_claro(O, Tm=None, thr=200): return (O[..., :3].min(-1) > thr) & (O[..., 3] > 200)
def S_titulo(O, Tm):
    fill = (np.abs(O[..., :3] - (0, 37, 98)).max(-1) < 8) & (np.abs(O[..., 3] - 128) < 6)
    return fill | ((O[..., 0] > 70) & (O[..., 3] > 170))
if __name__ == '__main__':
    grupo = sys.argv[1]; rows = []; filtro = sys.argv[2] if len(sys.argv) > 2 else None
    if grupo == 'titulo':
        for n, en, pt in [('mn_tt_menu00', 'Start', 'Iniciar'), ('mn_tt_menu03', 'Load', 'Carregar'), ('mn_tt_menu04', 'Gallery', 'Galeria'),
                          ('mn_tt_menu05', 'Config', 'Opções'), ('mn_tt_menu06', 'Exit', 'Sair'), ('mn_tt_menu07', 'Resume', 'Continuar')]:
            faz(n, en, pt, S_fn=S_titulo, ros=(1,), co_pct=(20, 50, 80, 97), margem=9, rows=rows, sxs=np.arange(0.9, 1.0, 0.02), trks=(-1, -0.5, 0))
    if grupo == 'mw':
        def S_branco(O, Tm):
            m = (O[..., :3].min(-1) > 175) & (O[..., 3] > 200) & (O[..., :3].max(-1) - O[..., :3].min(-1) < 60)
            m[:, :4] = False; m[:, -4:] = False; m[:3] = False; m[-3:] = False
            return m
        L = [('c00', 'Back', 'Voltar'), ('c01', 'Log', 'Histórico'), ('c02', 'Voice', 'Voz'), ('c03', 'V.Spd', 'Vel.Voz'), ('c05', 'Skip', 'Pular'),
             ('c06', 'A.Skip', 'Pular+'), ('c07', 'Close', 'Fechar'), ('c08', 'Q.Save', 'S.Rápido'), ('c09', 'Q.Load', 'C.Rápido'), ('c10', 'Save', 'Salvar'),
             ('c11', 'Load', 'Carregar'), ('c12', 'Title', 'Título'), ('c13', 'Quit', 'Sair'), ('c14', 'Memory', 'Memórias'), ('c15', 'Config', 'Opções'), ('c16', 'Tweet', 'Tuitar')]
        if len(sys.argv) > 2: L = [x for x in L if x[0] in sys.argv[2].split(',')]
        todos = ['mn_mw_mw00c%02d' % k for k in range(17)]
        prepara_grupo_sim(todos, lambda O: S_branco(O, None), zona_comum=(0, 17, 0, 14))
        for c, en, pt in L:
            grande = U.quadros('mn_mw_mw00' + c)[0][1].size == (85, 27)
            faz('mn_mw_mw00' + c, en, pt, fundo='grupo', tams=range(15, 19) if grande else range(12, 16), sxs=np.arange(0.7, 1.1, 0.04), fontes=('cambriab',), ros=(0,), ro_render=1, S_fn=S_branco,
                co_pct=(5, 20, 40, 60), margem=6, rows=rows, trks=(0, 0.5, 1, 1.5, 2, 2.5, 3), halo2=False, desl=3)
    if grupo == 'sn':
        def S_br(O, Tm=None, azul=False):
            if azul:
                m = (O[..., 0] > 110) & (O[..., 3] > 200); m[:31] = False; m[67:] = False
            else: m = (O[..., :3].min(-1) > 200) & (O[..., 3] > 200) & (O[..., :3].max(-1) - O[..., :3].min(-1) < 45)
            fora = np.pad(O[..., 3] < 200, 1, constant_values=True)
            borda = texto.dilata(fora.astype(np.float32), 8)[1:-1, 1:-1] > 0.3
            return m & ~borda
        for t in ('sva', 'svb', 'mw', 'qm', 'mme'):
            for k, en, pt in (('00', 'Yes', 'Sim'), ('01', 'No', 'Não')):
                faz('mn_%s_cfm_pbtn%s' % (t, k), en, pt, fundo='lama', zona=5 if t in ('mw', 'qm') else 3, S_fn=(lambda O, T: S_br(O, T, True)) if t in ('mw', 'qm') else S_br, fontes=('cambriab', 'georgiab', 'timesb', 'bonumb'),
                    ros=(0,), ro_render=1, co_pct=(5, 20, 40, 60), margem=8, rows=rows, sxs=np.arange(0.8, 1.16, 0.04), trks=(-1, 0, 1), halo2=True, desl=3)
    if grupo == 'galeria':
        SER = ('georgiab', 'bonumb', 'cambriab', 'timesb', 'scholab')
        geo_tab = None
        for k, en, pt in (('01', 'Monster', 'Monstros'), ('00', 'Friend', 'Amigos'), ('02', 'Quest', 'Missões')):
            if k == '02':
                O = arr(U.quadros('mn_mma_tab_pbtn02')[0][1]); S = S_contorno(O, None, 105)
                geo_tab = F.geo_fit(S, 'Quest', ('bonumb',), ros=(2,), tams=(24,), sxs=(1.04,), trks=(1,))
            faz('mn_mma_tab_pbtn' + k, en, pt, fundo='lama', zona=3, geo=geo_tab, S_fn=lambda O, T: S_contorno(O, T, 105), fontes=('bonumb',), ros=(1, 1.5, 2),
                co_pct=(40, 55, 70), margem=10, rows=rows, sxs=np.arange(0.8, 1.2, 0.04), trks=(-0.5, 0, 0.5, 1), halo2=True, desl=2)
        def S_alto(O, T=None, borda=3):
            fora = np.pad(O[..., 3] < 170, 1, constant_values=True)
            return (O[..., 3] > 200) & ~(texto.dilata(fora.astype(np.float32), borda)[1:-1, 1:-1] > 0.3)
        # Sair: quadro 0 = letra escura com contorno claro; quadros 1-4 = letra clara com contorno escuro, mais espaçada
        faz('mn_ex_exit_pbtn00', 'Exit', 'Sair', fundo='lama', zona=5, S_fn=lambda O, T: S_contorno(O, T, 150), fontes=('bonumb',), ros=(1, 1.5, 2), ro_render=(2,),
            co_pct=(None,), extra={'co_fix': (255, 255, 255), 'cf_fix': (255, 255, 255), 'anel': 2, 'anel_c': (0, 0, 0), 'fa': 255, 'gk': 0, 'hk': 0, 'sem_brilho': True}, margem=8, rows=rows, sxs=np.arange(0.8, 1.3, 0.04), trks=(-0.5, 0, 0.5, 1, 1.5), halo2=True, desl=2, quadros=[0, 3, 4], ref=0)
        def S_exit1(O, T=None):
            fora = np.pad(O[..., 3] < 40, 1, constant_values=True)
            far = ~(texto.dilata(fora.astype(np.float32), 4)[1:-1, 1:-1] > 0.3)
            return (O[..., :3].min(-1) > 180) & (O[..., 3] > 200) & far
        faz('mn_ex_exit_pbtn00', 'Exit', 'Sair', fundo='lama', zona=6, S_fn=S_exit1, fontes=('bonumb',), ros=(0,), ro_render=(1, 1.5, 2),
            co_pct=(None,), extra={'co_fix': (0, 0, 0), 'sem_brilho': True}, margem=8, rows=rows, sxs=np.arange(0.8, 1.3, 0.04), trks=(1, 2, 3, 4, 5, 6, 7), halo2=False, desl=2, quadros=[1, 2], ref=1)
        for t, en, pt in (('cm', 'Event', 'Eventos'), ('bm', 'B.Ground', 'Cenários'), ('mm', 'Music', 'Músicas')):
            n = 'mn_ex_%s_navi_pbtn09' % t; Q = U.quadros(n)
            faz(n, en, pt, fundo='zero', S_fn=lambda O, T: (O[..., :3].min(-1) > 100) & (O[..., 3] > 100), fontes=('times', 'georgia', 'pala'), ros=(0,),
                ro_render=(2, 2.5, 3, 3.5), extra={'oa': 179 / 255, 'cf_pct': 92}, alinha='dir', co_pct=(None,), margem=3, rows=rows,
                sxs=np.arange(0.8, 1.2, 0.04), trks=(-0.5, 0, 0.5, 1), halo2=False, desl=2, quadros=[0], ref=0)
            faz(n, en, pt, fundo='zero', S_fn=lambda O, T: O[..., 3] > 200, fontes=('times', 'georgia', 'timesb', 'pala'), ros=(0, 1),
                ro_render=(1, 1.5), alinha='dir', co_pct=(80, 95), margem=3, rows=rows,
                sxs=np.arange(0.8, 1.2, 0.04), trks=(-0.5, 0, 0.5, 1), halo2=True, desl=2, quadros=list(range(1, len(Q))), ref=1)
    if grupo == 'pequenos':
        # mapa: rótulos do ambiente (Arial branca, fundo transparente)
        env = (('SCALE', 'ZOOM'), ('FLICK', 'ARRASTAR'), ('ARROW', 'SETAS'), ('KEY', 'TECLAS'), ('HELP', 'AJUDA'), ('AUTOSKIP', 'AUTOPULAR'))
        for i, (en, pt) in enumerate(env):
            if filtro and filtro not in 'env': break
            faz('mp_env_label00', en, pt, fundo='zero', S_fn=lambda O, T: (O[..., 3] > 120) & (O[..., :3].min(-1) > 120), fontes=('arial', 'arialb', 'tahoma', 'segoe'),
                ros=(0,), co_pct=(None,), margem=1, rows=rows, sxs=np.arange(0.7, 1.25, 0.05), trks=(-0.5, 0, 0.5, 1), halo2=True, desl=1, quadros=[i], ref=i)
        if not filtro or filtro == 'new':
            for i, (en, pt) in enumerate((('New', 'Novo'), ('Update', 'Atualizado'))):
                faz('mn_mme_new00', en, pt, fundo='zero', S_fn=lambda O, T: (O[..., 3] > 200) & (O[..., :3].min(-1) > 215), fontes=('verdanaz', 'segoeuiz'),
                    ros=(1, 1.5, 2, 2.5), co_pct=(2, 5, 10), extra={'cf_fix': (255, 255, 255)}, margem=1, rows=rows, sxs=np.arange(0.7, 1.25, 0.05), trks=(-1, -0.5, 0, 0.5), halo2=True, desl=1, quadros=[i], ref=i)
        if not filtro or filtro == 'cha':
            Oc = arr(U.quadros('mn_mh_cha00')[5][1]); Sc = (Oc[..., 3] > 200) & (Oc[..., 2] > Oc[..., 0] + 50) & (Oc[..., :3].mean(-1) < 140)
            faz('mn_mh_cha00', 'Other', 'Outros', extra={'cf_fix': (19, 47, 161), 'co_fix': (255, 255, 255), 'sem_brilho': True, 'hr': 1, 'hg': 1, 'hk': 1.2, 'ch': np.array((146, 253, 255), np.float32)}, fundo='zero', S_fn=lambda O, T: (O[..., 3] > 200) & (O[..., 2] > O[..., 0] + 50) & (O[..., :3].mean(-1) < 140),
                fontes=('timesb',), ros=(1, 1.5, 2), ro_render=(1,), co_pct=(None,), margem=2, rows=rows,
                sxs=np.arange(0.8, 1.3, 0.05), trks=(0, 1, 2, 3, 4), halo2=False, desl=1, quadros=[5], ref=5)
        if not filtro or filtro == 'svc':
            for i, (en, pt) in enumerate((('new!', 'novo!'), ('next', 'próximo'))):
                faz('mn_svc_sb_new00', en, pt, fundo='zero', S_fn=lambda O, T: (O[..., 3] > 200) & (O[..., 0] > 190) & (O[..., 1] > 170) & (O[..., 2] < 140),
                    fontes=('bonumbi', 'scholabi'), ros=(1, 1.5, 2, 2.5, 3), ro_render=(2, 2.5, 3), co_pct=(30, 50, 70), margem=1, rows=rows, larg=68,
                    sxs=np.arange(1.0, 1.75, 0.05), trks=(-1, -0.5, 0, 0.5), tams=range(13, 19), halo2=True, desl=1, quadros=[i], ref=i, alinha='esq')
        if not filtro or filtro == 'svc':   # quadro 2 = "próximo" com "novo!" por cima (mesmo deslocamento do original: 14, 9)
            P0 = np.asarray(Image.open(OUT + 'mn_svc_sb_new00__0.png').convert('RGBA')).astype(np.float32)
            P1 = np.asarray(Image.open(OUT + 'mn_svc_sb_new00__1.png').convert('RGBA')).astype(np.float32)
            Hh, Ww = P0.shape[:2]; dx, dy = 14, 9; Sh = np.zeros_like(P0); Sh[dy:, dx:] = P0[:Hh - dy, :Ww - dx]
            a = Sh[..., 3:] / 255; b = P1[..., 3:] / 255; ao = a + b * (1 - a)
            R = np.concatenate([(Sh[..., :3] * a + P1[..., :3] * b * (1 - a)) / np.maximum(ao, 1e-3), ao * 255], -1)
            F.img(R).save(OUT + 'mn_svc_sb_new00__2.png'); rows.append([U.quadros('mn_svc_sb_new00')[2][1], F.img(R), F.img(R)])
        if not filtro or filtro == 'now':   # mapa "NowLoading..." (13 quadros de 1 letra) -> "Carregando..."; reaproveita a, n, d, o, g e os pontos
            n = 'mp_su_now00'; Q = U.quadros(n); ITA = ('georgiai', 'timesi', 'cambriai', 'palai', 'constani', 'bonumi', 'scholai', 'pagellai', 'termesi')
            Sb = lambda O, T: (O[..., 3] > 150) & (O[..., :3].min(-1) > 150)
            g0 = F.geo_fit(Sb(arr(Q[3][1]), None), 'L', ITA, ros=(0,), trks=(0,), sxs=np.arange(0.8, 1.25, 0.05))
            print('now geo', g0['fn'], g0['tam'], g0['iou'])
            for i, en, pt in ((0, 'N', 'C'), (2, 'w', 'r'), (3, 'L', 'r'), (4, 'o', 'e')):
                faz(n, en, pt, fundo='zero', S_fn=Sb, fontes=(g0['fn'],), tams=(g0['tam'],), ros=(0,), ro_render=(0, 0.5), co_pct=(None,), margem=0, rows=rows,
                    sxs=np.arange(0.8, 1.25, 0.05), trks=(0,), halo2=True, desl=1, quadros=[i], ref=i)
            for i, j in ((1, 5), (5, 9), (6, 5), (7, 8), (8, 6), (9, 1)):
                Q[j][1].convert('RGBA').save(OUT + '%s__%d.png' % (n, i)); rows.append([Q[i][1], Q[j][1], Q[j][1]])
        if not filtro or filtro == 'stop':
            def fundo_stop(O, i):
                T = O.copy(); T[:, 205:] = O[:, 186:187] if O[12, 186, 3] > 0 else 0
                return T
            faz('mn_ex_mm_stop_pbtn00', 'Stop', 'Parar', fundo=fundo_stop, S_fn=lambda O, T: np.pad((O[:, 205:, 3] > 150) & (O[:, 205:, :3].min(-1) > 150), ((0, 0), (205, 0))),
                fontes=('arial', 'tahoma', 'segoe', 'arialb', 'verdanab', 'trebb'), ros=(0,), co_pct=(None,), margem=1, rows=rows, alinha='esq', larg=40,
                sxs=np.arange(0.8, 1.25, 0.05), trks=(-0.5, 0, 0.5, 1, 1.5), halo2=False, desl=1, ref=0, extra={'sh': (1, 1, 0.7)})
    if grupo == 'qm':   # menu rápido: rótulos dentro dos ícones redondos
        def S_qm(O, T=None):
            Hh, Ww = O.shape[:2]; caixa = np.zeros((Hh, Ww), bool); caixa[58:79, 14:76] = True
            fora = np.pad(O[..., 3] < 200, 1, constant_values=True)
            caixa &= ~(texto.dilata(fora.astype(np.float32), 7)[1:-1, 1:-1] > 0.3)
            R = O[..., 0]; thr = max(140, float(np.median(R[caixa])) + 40)
            S = caixa & (R > thr)
            lab, k = ndimage.label(S)
            for j, sl in enumerate(ndimage.find_objects(lab), 1):
                if (lab[sl] == j).sum() < 4: S[lab == j] = False
            return S
        for k, en, pt in (('00', 'Skip', 'Pular'), ('01', 'Save', 'Salvar'), ('02', 'Load', 'Carregar'), ('03', 'Config', 'Opções'), ('04', 'Back', 'Voltar')):
            if filtro and k not in filtro.split(','): continue
            Su = np.zeros((90, 90), bool)
            for q in U.quadros('mn_qm_menu_pbtn' + k): Su |= S_qm(arr(q[1]))
            faz('mn_qm_menu_pbtn' + k, en, pt, fundo='lama', zona=3, S_fn=S_qm, S_limpo=Su, fontes=('timesb', 'georgiab', 'bonumb', 'scholab', 'cambriab', 'palab'),
                ros=(0,), ro_render=(0, 1), co_pct=(30, 60), margem=None, larg=(56 if k == '02' else 64), rows=rows, sxs=np.arange(0.8, 1.25, 0.05), trks=(-0.5, 0, 0.5, 1),
                halo2=True, desl=3, ref=0)
    if grupo == 'copy':   # aba "Copy" dos espaços de salvar/carregar (sva azul, svb rosa); 3 estilos de quadro
        def caixa(O, y0=54, y1=72, x0=24, x1=60):
            c = np.zeros(O.shape[:2], bool); c[y0:y1, x0:x1] = True; return c
        def S_a(O, T=None): return ndimage.binary_fill_holes(caixa(O) & (O[..., :3].min(-1) > 215) & (O[..., 3] > 200))
        def S_b(O, T=None):
            cor = (np.abs(O[..., 2] - O[..., 0]) > 45) & (O[..., 3] > 150) & caixa(O, x0=26, y1=70)
            return ndimage.binary_fill_holes(cor)
        def S_c(O, T=None):
            m = caixa(O, x0=27, y1=70) & (O[..., 3] > 25)
            return ndimage.binary_fill_holes(m)
        SER = ('bonumb', 'georgiab', 'timesb', 'scholab', 'cambriab')
        def fundo_aba(O, i):   # a aba é de cor chapada: pinta a área do texto com a cor da aba (tirada logo abaixo do texto)
            T = O.copy(); cor = O[70, 18]
            if cor[3] < 10:   # quadro desativado: aba transparente
                c = caixa(O, y0=59, x0=27, x1=57); T[c] = 0; return T
            yb = next(y for y in range(70, 84) if np.abs(O[y, 18, :3] - cor[:3]).max() > 20)   # borda de baixo da aba
            c = caixa(O, y0=55, y1=yb, x0=24, x1=58) & (O[..., 3] > 200)
            for y in range(55, yb):   # não mexe na borda diagonal da aba
                xo = np.where(O[y, :, 3] > 30)[0]
                if len(xo): c[y, :xo[0] + 3] = False
            T[c] = cor; return T
        for t in ('sva', 'svb'):
            if filtro and t not in filtro: continue
            n = 'mn_%s_sb_copy00' % t
            for qs, Sf, ros_r, ex in (([0, 1, 3, 4], S_a, (1,), None), ([2], S_a, (1,), None), ([5, 6, 8, 9], S_b, (1,), {'cf_fix': (255, 255, 255)}),
                                      ([7], S_b, (1,), {'cf_fix': (255, 255, 255)}), ([10, 11, 13, 14], S_c, (0, 0.5), None), ([12], S_c, (0, 0.5), None)):
                faz(n, 'Copy', 'Copiar', fundo=fundo_aba, S_fn=Sf, fontes=SER, ros=(0,), ro_render=ros_r, co_pct=(30, 60, 90), margem=None, larg=36, extra=ex,
                    rows=rows, sxs=np.arange(0.8, 1.3, 0.05), trks=(-0.5, 0, 0.5, 1), halo2=False, desl=2, quadros=qs, ref=qs[0])
    if grupo == 'body':   # espaço vazio "No Data" -> "Vazio" (texto cinza sobre a engrenagem-marca d'água)
        def S_nd(O, T=None):
            c = np.zeros(O.shape[:2], bool); c[30:62, 75:188] = True
            return c & (O[..., 0] < 206) & (O[..., 3] > 200)
        for t in ('sva', 'svb'):
            if filtro and t not in filtro: continue
            import engrenagem
            def fundo_eng(O, i):   # engrenagem tem simetria de 90° (centro 137,5; 46): copia os quadrantes; o miolo que sobra vai pro LaMa
                txt = np.zeros(O.shape[:2], bool); txt[36:60, 90:186] = True
                m = cv2.dilate((txt & (O[..., 0] < 252)).astype(np.uint8), np.ones((3, 3))) > 0
                yy, xx = np.mgrid[:O.shape[0], :O.shape[1]]; longe = np.hypot(xx - 137.5, yy - 46.0) > 35
                T, resto = engrenagem.limpa(O, m & ~longe, 137.5, 46.0, 4); T[m & longe] = 255
                return fundo_lama(T, resto, 1) if resto.any() else T
            faz('mn_%s_sb_body00' % t, 'No Data', 'Vazio', fundo=fundo_eng, S_fn=S_nd, fontes=('georgiab', 'timesb', 'bonumb', 'scholab', 'cambriab', 'palab', 'pagellab'),
                ros=(0,), co_pct=(None,), margem=None, rows=rows, sxs=np.arange(0.85, 1.2, 0.05), trks=(-0.5, 0, 0.5, 1), halo2=False, desl=1, ref=0, extra={'sem_brilho': True})
    if grupo == 'cab':   # títulos das telas (letra preta, contorno branco) por cima do enfeite de folhas
        S_cab = lambda O, T=None: ndimage.binary_fill_holes((O[..., :3].max(-1) < 90) & (O[..., 3] > 200))
        for n, en, pt in (('mn_sva_bg01', 'Save', 'Salvar'), ('mn_svb_bg01', 'Load', 'Carregar'), ('mn_cfe_bg01', 'Config', 'Opções'),
                          ('mn_mme_bg01', 'Memory', 'Memórias')):
            if filtro and filtro not in n: continue
            faz(n, en, pt, fundo='lama', zona=4, S_fn=S_cab, fontes=('bonumb', 'georgiab', 'timesb', 'scholab', 'cambriab', 'caslonb'), crop=(0, 0, 400, 70),
                ros=(0,), ro_render=(1.5, 2, 2.5), co_pct=(None,), extra={'co_fix': (255, 255, 255), 'cf_fix': (0, 0, 0)}, margem=0, larg=380, alinha='esq',
                rows=rows, sxs=np.arange(0.85, 1.25, 0.05), trks=(-0.5, 0, 0.5, 1, 1.5), halo2=False, desl=1)
        if not filtro or 'qm' in filtro:   # menu rápido: título quase transparente (alfa ≤ 91)
            def S_q(O, T=None):
                L = (O[..., :3].min(-1) > 200) & (O[..., 3] > 40); return ndimage.binary_fill_holes(L) & ~L
            faz('mn_qm_bg01', 'Quick menu', 'Menu rápido', fundo='zero', S_fn=S_q, fontes=('bonumb', 'georgiab', 'timesb', 'scholab', 'cambriab'), crop=(0, 280, 400, 340),
                ros=(0,), ro_render=(1, 1.5, 2, 2.5), co_pct=(None,), extra={'co_fix': (255, 255, 255), 'oa': 89 / 255, 'fa_fix': 0, 'cf_fix': (0, 0, 0), 'sem_brilho': True},
                margem=0, larg=330, alinha='esq',
                rows=rows, sxs=np.arange(0.85, 1.25, 0.05), trks=(-0.5, 0, 0.5, 1, 1.5, 2), halo2=True, desl=1)
    folha.folha(rows, ZOOM + 'ui_%s.png' % grupo, esc=3, fundo=(0, 0, 0, 255))
