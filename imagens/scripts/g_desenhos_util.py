import numpy as np
from collections import deque
def componentes(esc):
    H, W = esc.shape; lab = np.zeros((H, W), np.int32); caixas = []; n = 0
    ys, xs = np.nonzero(esc)
    for y, x in zip(ys, xs):
        if lab[y, x]: continue
        n += 1; lab[y, x] = n; dq = deque([(y, x)]); ya = yb = y; xa = xb = x
        while dq:
            cy, cx = dq.popleft()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < H and 0 <= nx < W and esc[ny, nx] and not lab[ny, nx]:
                        lab[ny, nx] = n; dq.append((ny, nx)); ya = min(ya, ny); yb = max(yb, ny); xa = min(xa, nx); xb = max(xb, nx)
        caixas.append((ya, yb + 1, xa, xb + 1))
    return lab, caixas
def difunde(R, m, it=200):
    V = R.copy(); conhecido = ~m & ~((R[..., :3].mean(-1) < 170) & (R[..., 3] > 30))   # só fundo claro serve de fonte
    for _ in range(it):
        if conhecido.all(): break
        acc = np.zeros_like(V); cnt = np.zeros(m.shape, np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sv = np.roll(V, (dy, dx), (0, 1)); sk = np.roll(conhecido, (dy, dx), (0, 1))
            acc += sv * sk[..., None]; cnt += sk
        novo = (~conhecido) & (cnt > 0); V[novo] = acc[novo] / cnt[novo][:, None]; conhecido = conhecido | novo
    for _ in range(4):  # alisa só o miolo preenchido
        acc = sum(np.roll(V, (dy, dx), (0, 1)) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0))) / 5; V[m] = acc[m]
    R[m] = V[m]
