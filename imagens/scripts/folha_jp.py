import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
import sys,os
sys.path.insert(0,(RAIZ + '/ferramentas')); import g00
from PIL import Image, ImageDraw
G=(RAIZ + '/backup/g00')
J=(JP_DIR + r'/g00')
def folha(nomes,out,cols=2,larg=760,lado=True):
    rows=[]
    for n in nomes:
        par=[]
        for base in ((J,G) if lado else (J,)):
            p=os.path.join(base,n)
            if not os.path.exists(p): par.append(Image.new('RGBA',(10,10))); continue
            im=[i for r,i in g00.quadros(p) if i][0]; bb=im.getbbox(); im=im.crop(bb) if bb else im
            bg=Image.new('RGBA',im.size,(150,150,150,255)); bg.alpha_composite(im); par.append(bg)
        rows.append((n,par))
    hs=[max(p.height for p in par)+16 for n,par in rows]
    H=sum(hs[k] for k in range(0,len(rows),cols))+20
    S=Image.new('RGB',(larg*cols,H),(90,40,40)); d=ImageDraw.Draw(S); y=0
    for k in range(0,len(rows),cols):
        for c in range(cols):
            if k+c>=len(rows): break
            n,par=rows[k+c]; x=c*larg; d.text((x+2,y),n,fill=(255,255,0)); xx=x
            for p in par: S.paste(p,(xx,y+14)); xx+=p.width+6
        y+=max(hs[k:k+cols])
    S.save(out); return S.size
if __name__=='__main__':
    import re
    L=[n for n in open((RAIZ + '/analise/g00_diferentes_md5.txt')).read().split() if re.match(sys.argv[1],n)]
    print(folha(L,sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 2, int(sys.argv[4]) if len(sys.argv)>4 else 760))
