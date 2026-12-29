# Utilidades para textos de várias linhas (faixas pelo miolo da letra)
import numpy as np
def claro(O, lim=200):
    return (O[..., 3] > 200) & (O[..., :3].min(-1) > lim)
def escuro(O, lim=90):
    return (O[..., 3] > 200) & (O[..., :3].max(-1) < lim)
def faixas(mask, minimo=2, junta=1):
    rows = mask.any(1); S = []; s = None
    for y, v in enumerate(rows):
        if v and s is None: s = y
        if not v and s is not None: S.append([s, y]); s = None
    if s is not None: S.append([s, len(rows)])
    out = []
    for a, b in S:
        if out and a - out[-1][1] <= junta: out[-1][1] = b
        else: out.append([a, b])
    return [tuple(x) for x in out if x[1] - x[0] >= minimo]
