import cv2,numpy as np,sys
from concurrent.futures import ThreadPoolExecutor
P="f5n/f%05d_eye.png"
def white(im,sat=.50,er=61):
    g=cv2.GaussianBlur(im.astype("f4"),(0,0),14); mx,mn=g.max(2),g.min(2); m=((mx>48)&((mx-mn)/(mx+1e-3)<sat)).astype("u1"); c,l,st,_=cv2.connectedComponentsWithStats(m); m=(l==1+st[1:,4].argmax()).astype("u1"); return cv2.erode(m,np.ones((er,er),"u1"))
def level(im):
    r=im[...,2].astype("f4"); r/=np.maximum(cv2.GaussianBlur(r,(0,0),30),8); r=cv2.GaussianBlur(r,(0,0),1.2); r=cv2.blur(r,(121,1)); return r-cv2.GaussianBlur(r,(1,85),sigmaX=.01,sigmaY=14)
def one(n):
    im=cv2.imread(P%n); m=white(im); d=level(im); return n,float(d[m>0].std()*1000),float(m.mean()*100)
if __name__=="__main__":
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,range(588,660)))
    print(" ".join("%d:%.1f"%(n,s) for n,s,_ in R)); print("white area %.1f..%.1f %%"%(min(r[2] for r in R),max(r[2] for r in R)))
