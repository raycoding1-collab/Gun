import cv2,numpy as np
from combfix import *
def fix(n):
    im=cv2.imread(P%n); w=cv2.GaussianBlur(white(im,.50,41).astype("f4"),(0,0),14); w=np.clip(w*1.6-.5,0,1); f=im.astype("f4")
    for _ in range(2):
        d=np.zeros_like(f)
        for c in range(3):
            r=f[...,c]/np.maximum(cv2.GaussianBlur(f[...,c],(0,0),30),8); r=cv2.GaussianBlur(r,(0,0),1.0); r=cv2.GaussianBlur(r,(0,0),sigmaX=38,sigmaY=.01); d[...,c]=r-cv2.GaussianBlur(r,(1,85),sigmaX=.01,sigmaY=14)
        a=d.mean(2); a=np.sign(a)*np.maximum(np.abs(a)-.0015,0); f=f/(1+np.clip(a*w,-.3,.3))[...,None]
    o=np.clip(np.floor(f+np.random.default_rng(n).random(im.shape[:2]+(1,),"f4")*.999),0,255).astype("u1"); return im,o,w
if __name__=="__main__":
    q=[]
    for n in (607,611,625,626,627):
        im,o,w=fix(n); cv2.imwrite(f"work/comb_{n}.png",o); m=white(im); print(n,"comb %.1f -> %.1f"%(level(im)[m>0].std()*1000,level(o)[m>0].std()*1000),"largest change",int(np.abs(im.astype(int)-o).max()))
        c=lambda x:cv2.resize(x[300:1200,500:1700],(480,360),interpolation=cv2.INTER_AREA).astype("f4"); a,b=c(im),c(o); M=a.reshape(-1,3).mean(0); g=lambda x:np.clip((x-M)*1.8+110,0,255).astype("u1"); q.append(np.vstack([g(a),g(b)]))
    cv2.imwrite("rev/comb3.jpg",np.hstack(q[:4]),[1,94]); cv2.imwrite("rev/comb4.jpg",q[4],[1,94])
