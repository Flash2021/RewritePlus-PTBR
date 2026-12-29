import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Fundos das telas de config (mn_cfb/cfc/cfd_bg02, 1280x720): títulos e rótulos sobre quadros lisos
import sys, os
sys.path.insert(0, (RAIZ + r'/imagens/scripts'))
import caixa as K, numpy as np, folha
from PIL import Image
E, D_, C = 'esq', 'dir', 'centro'
SPEC = {
 'mn_cfb_bg02': [((68, 135, 200, 163), 'Display mode', 'Modo de tela', E), ((64, 190, 210, 222), 'Date display', 'Mostrar data', E),
   ((68, 249, 228, 281), 'Display speed', 'Velocidade de exibição', E), ((88, 285, 170, 306), 'Character', 'Personagens', E),
   ((88, 318, 185, 339), 'Background', 'Cenários', E), ((88, 351, 165, 372), 'Event CG', 'CGs de evento', E),
   ((88, 384, 190, 405), 'Text window', 'Janela de texto', E), ((88, 417, 185, 438), 'Quick menu', 'Menu rápido', E),
   ((88, 450, 196, 471), 'System menu', 'Menu do sistema', E), ((66, 505, 220, 537), 'Message skip', 'Pular mensagens', E),
   ((68, 566, 180, 597), 'Autosave', 'Salvamento automático', E), ((664, 132, 852, 164), 'Right click menu', 'Menu do botão direito', E),
   ((664, 298, 900, 330), 'Confirmation dialogs', 'Mensagens de confirmação', E), ((662, 471, 825, 503), 'Other settings', 'Outros ajustes', E)],
 'mn_cfc_bg02': [((68, 132, 192, 164), 'Text speed', 'Velocidade do texto', E), ((68, 244, 302, 276), 'Window background', 'Fundo da janela', E),
   ((664, 132, 882, 164), 'Auto mode settings', 'Ajustes do modo automático', E),
   ((700, 205, 1112, 238), 'This function allows the text to automatically proceed after a\nspecified wait time has elapsed. The wait time is calculated as follows.',
    'Com esta função, o texto avança sozinho depois de um tempo de espera.\nO tempo de espera é calculado assim:', E),
   ((680, 330, 745, 346), 'Text Time', 'Por letra', E), ((680, 373, 774, 389), 'Minimum Time', 'Tempo mínimo', E),
   ((672, 421, 895, 437), 'Wait time when displaying 10 characters', 'Espera ao exibir 10 letras', E),
   ((686, 262, 1030, 286), 'Wait Time = (Displayed Text x Text Time) + Delay Time', 'Espera = (Letras exibidas x Por letra) + Tempo mínimo', 'pil'),
   ((813, 333, 848, 345), 'Seconds', 'seg.', E), ((813, 376, 848, 388), 'Seconds', 'seg.', E), ((991, 424, 1027, 436), 'Seconds', 'seg.', E)],
 'mn_cfd_bg02': [((298, 284, 614, 304), 'BGM volume is lowered during voice playback', 'Abaixa a música enquanto uma voz toca', D_),
   ((68, 456, 205, 488), 'Voice speed', 'Velocidade da voz', E), ((105, 516, 468, 536), 'Voice playback speed can be increased from 1x to 3x.', 'A velocidade da voz pode ir de 1x até 3x.', E),
   ((666, 132, 938, 164), 'Character-specific voices', 'Vozes por personagem', E),
   ((666, 160, 1054, 176), 'Only a specific portion of Kotarou voiced lines will be played back.', 'O Kotarou só tem voz em parte das falas.', E),
   ((666, 522, 858, 554), 'Playback settings', 'Ajustes de reprodução', E)],
}
def limpa_moda(a, x0, y0, x1, y1, viz=160):
    H, W = a.shape[:2]
    for y in range(y0, y1):
        seg = np.concatenate([a[y, max(0, x0 - viz):x0], a[y, x1:min(W, x1 + viz)]]).reshape(-1, 4).astype(np.int32)
        seg = seg[seg[:, 3] == 255]
        cor, cnt = np.unique(seg, axis=0, return_counts=True)
        m = a[y, x0:x1, 3] == 255; a[y, x0:x1][m] = cor[cnt.argmax()]
    return a
GEO = {'T': ('segoesb', 28, 0.85, 0)}
def capsula(a, x0=676, x1=1040, y0=252, y1=296, cor=(91, 105, 156)):
    # redesenha a pílula lisa da fórmula (ajuste da forma nas partes sem texto)
    O = a[y0:y1, x0:x1, :3].copy(); fundo = np.array([43, 46, 85], np.float32); c = np.array(cor, np.float32)
    yy, xx = np.mgrid[y0:y1, x0:x1]; ok = (yy < 264) | (yy > 285) | (xx < 684) | (xx > 1032)
    ss = (np.arange(4) + 0.5) / 4
    def cob(L, R, T, B):
        r = (B - T) / 2; cy = (T + B) / 2; acc = 0
        for dy in ss:
            for dx in ss:
                X = xx + dx; Y = yy + dy
                cx = np.clip(X, L + r, R - r)
                acc = acc + (((X - cx) ** 2 + (Y - cy) ** 2) <= r * r)
        return acc / 16.0
    best = None
    for L in np.arange(678, 683, 0.5):
        for R in np.arange(1033, 1039, 0.5):
            for T in np.arange(256.5, 260, 0.5):
                for B in np.arange(288, 292, 0.5):
                    cv = cob(L, R, T, B)[..., None]; P = fundo * (1 - cv) + c * cv
                    e = np.abs(P - O)[ok].mean()
                    if best is None or e < best[0]: best = (e, L, R, T, B, P)
    print('capsula', [round(float(v), 2) for v in best[:5]])
    a[y0:y1, x0:x1, :3] = best[5]
    return a
def roda(n, rows):
    q = K.quadros(n)[0][1]; A = np.asarray(q.convert('RGBA')).astype(np.float32).copy()
    O0 = A.copy(); M = 5
    for (x0, y0, x1, y1), en, pt, al in SPEC[n]:
        if al != 'pil': limpa_moda(A, x0 - M, y0 - M, x1 + M, y1 + M)
    if n == 'mn_cfc_bg02': capsula(A)
    out = A.copy()
    for (x0, y0, x1, y1), en, pt, al in SPEC[n]:
        if al == 'pil':
            import pil_formula
            rows.append(list(pil_formula.faz(O0, out, en, pt))); continue
        P = 10; bx = (max(0, x0 - P), max(0, y0 - P), min(1280, x1 + P + 260), min(720, y1 + P + (14 if '\n' in pt else 0)))
        if al == D_: bx = (max(0, x0 - P - 200), bx[1], min(1280, x1 + P), bx[3])
        crop = Image.fromarray(O0[bx[1]:bx[3], bx[0]:bx[2]].astype(np.uint8), 'RGBA')
        Tm = A[bx[1]:bx[3], bx[0]:bx[2]].copy()
        pit = None
        if '\n' in en:
            import linhas
            pit = 16
        pil = al == 'pil'
        if pil: al = C
        grp = 'T' if (y1 - y0) >= 28 and '\n' not in en and not pil and en != 'Display mode' else ('I' if n == 'mn_cfb_bg02' and 280 < y0 < 480 else None)
        aj = K.ajusta(crop, Tm, en, al, pitch=pit, zona=(x0 - bx[0] - M, x1 - bx[0] + M), geo=GEO.get(grp))
        if grp and grp not in GEO and en not in ('Display mode', 'Date display'): GEO[grp] = aj['geo']
        larg = (600 if x0 < 640 else 1200) - x0 if al == E else (346 if pil else None)
        larg = {'slow': 30, 'fast': 32, 'Opacity': 57, 'Text Time': 74, 'Minimum Time': 91, 'Wait time when displaying 10 characters': 222}.get(en, larg)
        im, s2 = K.desenha(crop, Tm, pt, aj, larg)
        im = np.asarray(im).astype(np.float32)
        d = np.abs(im - Tm).max(-1) > 0
        out[bx[1]:bx[3], bx[0]:bx[2]][d] = im[d]
        rows.append([crop, K.img(aj['en']), K.img(im)]); print(n, en[:20], aj['geo'], aj['r'], aj['g'], aj['k'], round(aj['err'], 1), round(s2, 2))
    K.img(out).save(K.OUT + n + '.png')
if __name__ == '__main__':
    rows = []
    for n in (sys.argv[1:] or SPEC): roda(n, rows)
    folha.folha(rows, (RAIZ + r'/imagens/zoom/cfg.png'), esc=1)
