import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
import sys,omv,struct
M=(RAIZ + '/backup/omv_original/')
for n in sys.argv[1:]:
    d=open(M+n+'.omv','rb').read()
    novo=omv.refaz(d)
    if novo==d: print(n,'IDENTICO'); continue
    h1,p1,f1,o1=omv.le_omv(d); h2,p2,f2,o2=omv.le_omv(novo)
    print(n,'DIFERENTE', len(d),len(novo),'hdr',[ (i,a,b) for i,(a,b) in enumerate(zip(h1,h2)) if a!=b])
    for i,(a,b) in enumerate(zip(p1,p2)):
        if a!=b: print(' pag',i,a,b); break
    for i,(a,b) in enumerate(zip(f1,f2)):
        if a!=b: print(' quad',i,a,b); break
    for i in range(min(len(o1),len(o2))):
        if o1[i]!=o2[i]: print(' ogg byte',i); break
