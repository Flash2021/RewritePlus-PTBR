from PIL import Image
def folha(rows, out, esc=2, fundo=(150,150,150,255), sep=10):
    W=max(sum(im.width+sep for im in r) for r in rows)*esc; H=sum(max(im.height for im in r)+4 for r in rows)*esc
    S=Image.new('RGB',(W,H),(255,0,0)); y=0
    for r in rows:
        x=0
        for im in r:
            bg=Image.new('RGBA',im.size,fundo); bg.alpha_composite(im.convert('RGBA')); S.paste(bg.resize((im.width*esc,im.height*esc),Image.NEAREST),(x,y)); x+=(im.width+sep)*esc
        y+=(max(im.height for im in r)+4)*esc
    import os; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    S.save(out); return S.size
