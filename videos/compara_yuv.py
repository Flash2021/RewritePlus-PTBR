import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
import subprocess,numpy as np,sys
FF='ffmpeg'
a,b,W,H=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
pa=subprocess.Popen([FF,'-v','error','-i',a,'-f','rawvideo','-pix_fmt','yuv444p','-'],stdout=subprocess.PIPE)
pb=subprocess.Popen([FF,'-v','error','-i',b,'-f','rawvideo','-pix_fmt','yuv444p','-'],stdout=subprocess.PIPE)
sz=W*H*3;n=0;res=[]
while True:
    x=pa.stdout.read(sz); y=pb.stdout.read(sz)
    if len(x)<sz or len(y)<sz: break
    X=np.frombuffer(x,np.uint8).reshape(3,H,W).astype(np.int32); Y=np.frombuffer(y,np.uint8).reshape(3,H,W).astype(np.int32)
    def psnr(r):
        m=((X[:,r]-Y[:,r])**2).mean()
        return 99 if m==0 else 10*np.log10(255*255/m)
    res.append((psnr(slice(0,600)),psnr(slice(600,720)),psnr(slice(720,840)),psnr(slice(840,960))))
    n+=1
r=np.array(res); print('quadros',n)
for k,nm in enumerate(['topo 0-600','linha EN 600-720','mascara letra 720-840','mascara EN 840-960']):
    v=r[:,k]; print(nm,'min %.1f media(sem idênticos) %.1f idênticos %d'%(v.min(),v[v<99].mean() if (v<99).any() else 99,(v==99).sum()))
np.save('psnr.npy',r)
