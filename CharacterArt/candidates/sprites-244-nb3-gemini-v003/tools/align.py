import sys,numpy as np,cv2
from PIL import Image
def load_rgb(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
def align(gen_path, inp_path, roi=None):
    G=load_rgb(gen_path); I=load_rgb(inp_path); H,W=I.shape[:2]
    gi=cv2.cvtColor(G,cv2.COLOR_RGB2GRAY).astype(np.uint8); ii=cv2.cvtColor(I,cv2.COLOR_RGB2GRAY).astype(np.uint8)
    sift=cv2.SIFT_create(8000)
    m=None
    if roi is not None:
        m=np.zeros(ii.shape,np.uint8); x0,y0,x1,y1=roi; m[max(0,y0-150):y1+150,max(0,x0-150):x1+150]=255
    k1,d1=sift.detectAndCompute(ii,m); k2,d2=sift.detectAndCompute(gi,None)
    bf=cv2.BFMatcher(); ms=bf.knnMatch(d1,d2,k=2)
    good=[a for a,b in ms if a.distance<0.75*b.distance]
    src=np.float32([k1[a.queryIdx].pt for a in good]); dst=np.float32([k2[a.trainIdx].pt for a in good])
    A,inl=cv2.estimateAffinePartial2D(dst,src,method=cv2.RANSAC,ransacReprojThreshold=2.0,maxIters=5000)
    out=cv2.warpAffine(G,A,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
    return out,int(inl.sum()),A
