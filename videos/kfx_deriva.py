"""Modelo 'deriva' do kfx_pt (ed_kfx_en02: brilho colorido, partículas e entrada/saída em varredura).

Em vez de cores e fades fixos, cada quadro do PT é derivado do quadro ORIGINAL:
  - a linha EN é desenhada com a mesma fonte/parâmetros e alinhada ao original;
  - por coluna, mede no original: quanto do texto está visível (varredura/fade), a cor do
    contorno, a cor do miolo, a cor e a força do brilho (halo);
  - as partículas (pontinhos) são extraídas do original (top-hat fora do texto EN);
  - tudo é levado para o texto PT pela posição relativa na linha (início→fim).
"""
import numpy as np
from scipy import ndimage as nd

SIG_HALO = 1.5
JAN = 41   # janela (px) das medidas por coluna


def _media_col(val, peso, jan=JAN):
    """média ponderada por coluna, suavizada numa janela; devolve (media, peso_total)."""
    sv = (val * peso).sum(0)
    sp = peso.sum(0)
    k = np.ones(jan, np.float32)
    sv = np.convolve(sv, k, 'same')
    sp = np.convolve(sp, k, 'same')
    return np.where(sp > 1e-3, sv / np.maximum(sp, 1e-3), np.nan), sp


def _preenche(v):
    """preenche nan por interpolação/extremos."""
    x = np.arange(len(v))
    ok = ~np.isnan(v)
    if not ok.any():
        return np.zeros_like(v)
    return np.interp(x, x[ok], v[ok])


class Linha:
    def __init__(self, g_en, o_en, g_pt, o_pt):
        self.g_en, self.o_en = g_en, o_en
        self.g_pt, self.o_pt = g_pt, o_pt
        xs = np.where(o_en.max(0) > 0.5)[0]
        self.ex0, self.ex1 = xs.min(), xs.max()
        xs = np.where(o_pt.max(0) > 0.5)[0]
        self.px0, self.px1 = xs.min(), xs.max()
        # coluna de origem (EN) para cada coluna PT, pela posição relativa
        x = np.arange(1280, dtype=np.float32)
        u = (x - self.px0) / max(1, self.px1 - self.px0)
        self.src = self.ex0 + u * (self.ex1 - self.ex0)
        # regiões EN
        self.fora_en = ~nd.binary_dilation(o_en > 0.05, iterations=1)
        self.longe_en = ~nd.binary_dilation(o_en > 0.05, iterations=3)
        self.anel_en = (o_en > 0.95) & (g_en < 0.02)
        self.miolo_en = nd.binary_erosion(g_en > 0.95, iterations=1)
        self.corpo_en = nd.binary_erosion(o_en > 0.9, iterations=1)
        B = nd.gaussian_filter(o_en, SIG_HALO)
        self.B_en = B * self.fora_en
        self.halo_en = self.fora_en & (B > 0.08)
        # PT
        self.fora_pt = ~nd.binary_dilation(o_pt > 0.05, iterations=1)
        self.B_pt = nd.gaussian_filter(o_pt, SIG_HALO) * self.fora_pt
        self.gg_pt = np.where(o_pt > 0, g_pt / np.maximum(o_pt, 1e-6), 0)

    def _leva(self, perfil):
        """perfil por coluna EN -> por coluna PT."""
        return np.interp(self.src, np.arange(1280), perfil)

    def quadro(self, C, M):
        """C: 3x120x1280 (cor original), M: 120x1280 (máscara original, 0..255).
        Devolve (cor uint8, máscara uint8) da linha PT."""
        C = C.astype(np.float32)
        m = M.astype(np.float32) / 255.
        # visibilidade do texto por coluna
        vis = _media_col(m, self.corpo_en.astype(np.float32), jan=9)[0]
        vis = np.clip(_preenche(vis) / 0.97, 0, 1)
        # força do halo por coluna (já inclui a varredura)
        Bm = self.B_en
        num = np.convolve((m * Bm * self.halo_en).sum(0), np.ones(JAN), 'same')
        den = np.convolve((Bm * Bm * self.halo_en).sum(0), np.ones(JAN), 'same')
        amp = _preenche(np.where(den > 1e-2, num / np.maximum(den, 1e-2), np.nan))
        # cores por coluna (só onde visível)
        w_anel = (self.anel_en & (m > 0.4)).astype(np.float32)
        w_mio = (self.miolo_en & (m > 0.4)).astype(np.float32)
        w_hal = (self.halo_en & (m > 0.08)).astype(np.float32) * m
        # anel: 2 passadas, a 2a só com os pixels mais escuros que a média (tira brilho/partículas)
        y1 = _preenche(_media_col(C[0], w_anel)[0])
        w_anel = w_anel * (C[0] <= y1[None] + 4)
        anel = np.stack([_preenche(_media_col(C[c], w_anel)[0]) for c in range(3)])
        mio = np.stack([_preenche(_media_col(C[c], w_mio)[0]) for c in range(3)])
        hal = np.stack([_preenche(_media_col(C[c], w_hal)[0]) for c in range(3)])
        # partículas: top-hat da máscara longe do texto EN
        abre = nd.grey_opening(m, size=(5, 5))
        part = np.clip(m - abre, 0, 1) * self.longe_en
        part[part < 0.03] = 0
        # leva para o PT
        vis_p = self._leva(vis)[None]
        amp_p = np.clip(self._leva(amp), 0, 3)[None]
        anel_p = np.stack([self._leva(a) for a in anel])[:, None]
        mio_p = np.stack([self._leva(a) for a in mio])[:, None]
        hal_p = np.broadcast_to(np.stack([self._leva(a) for a in hal])[:, None], (3, 120, 1280))
        # partículas deformadas na horizontal pelo mesmo mapeamento
        yi, xi = np.mgrid[0:120, 0:1280].astype(np.float32)
        xs = np.broadcast_to(self.src[None], (120, 1280))
        part_p = nd.map_coordinates(part, [yi, xs], order=1, mode='constant')
        cpart = np.stack([nd.map_coordinates(C[c], [yi, xs], order=1, mode='nearest') for c in range(3)])
        # composição: texto, halo por baixo, partículas por cima
        a_t = self.o_pt * vis_p
        cor_t = mio_p * self.gg_pt[None] + anel_p * (1 - self.gg_pt)[None]
        a_h = np.clip(amp_p * self.B_pt, 0, 1)
        acc = hal_p * a_h[None]
        a = a_h.copy()
        acc = acc * (1 - a_t)[None] + cor_t * a_t[None]
        a = a * (1 - a_t) + a_t
        acc = acc * (1 - part_p)[None] + cpart * part_p[None]
        a = a * (1 - part_p) + part_p
        cor = np.where(a[None] > 1e-4, acc / np.maximum(a, 1e-4)[None], hal_p)
        return (np.clip(np.round(cor), 0, 255).astype(np.uint8),
                np.clip(np.round(255. * a), 0, 255).astype(np.uint8))
