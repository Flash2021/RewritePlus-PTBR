import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
import sys; sys.path.insert(0,(RAIZ + '/ferramentas'))
import g00, numpy as np, texto
from PIL import Image, ImageFilter
from g_desenhos_util import componentes
GE=(RAIZ + '/backup/g00/'); GJ=(JP_DIR + '/g00/')
def mascara_en(n):
    E=g00.quadros(GE+n+'.g00')[0][1].convert('RGB'); J=g00.quadros(GJ+n+'.g00')[0][1].convert('RGB')
    e=np.asarray(E).astype(np.float32); j=np.asarray(J).astype(np.float32)
    Le=e.mean(-1); bg=np.asarray(E.convert('L').filter(ImageFilter.MedianFilter(21))).astype(np.float32)
    esc=(bg-Le)>12; dif=texto.dilata((np.abs(e-j).max(-1)>25).astype(np.float32),2)>0.2
    return E,J,esc&dif,bg
if __name__=='__main__':
    for n in sys.argv[1:]:
        E,J,m,bg=mascara_en(n)
        big=texto.dilata(m.astype(np.float32),8)>0.2
        lab,cx=componentes(big)
        for (ya,yb,xa,xb) in cx:
            if (yb-ya)*(xb-xa)>300: print(n,(xa,ya,xb,yb), int(m[ya:yb,xa:xb].sum()))
