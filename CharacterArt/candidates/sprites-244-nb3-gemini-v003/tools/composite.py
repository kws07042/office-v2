import sys,os,glob,json,numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0,'/tmp/claude-0/s/756676976646/scratchpad/qa2')
from paths import final
AL='/tmp/claude-0/s/756676976646/scratchpad/genai/al/'
OUTD='/tmp/claude-0/s/756676976646/scratchpad/genai/final/'; os.makedirs(OUTD,exist_ok=True)
FB=json.load(open('/tmp/claude-0/s/756676976646/scratchpad/qa2/faceboxes.json'))
def ellipse(shape,cx,cy,rx,ry):
    y,x=np.mgrid[:shape[0],:shape[1]]; return (((x-cx)/rx)**2+((y-cy)/ry)**2<=1).astype(np.float32)
def composite(base_rel,gen_png,ells,out_name,sigma=3.0,match=True,edge=6):
    """base_rel: RGBA file whose alpha/body we keep. ells: list of (cx,cy,rx,ry) where gen RGB replaces base RGB."""
    B=np.asarray(Image.open(final(base_rel)).convert('RGBA')).astype(np.float32)
    G=np.asarray(Image.open(gen_png).convert('RGB')).astype(np.float32); G0=G.copy()
    m=np.zeros(B.shape[:2],np.float32)
    for e in ells: m=np.maximum(m,ellipse(m.shape,*e))
    hard=m.copy()
    m=nd.gaussian_filter(m,sigma)
    a=B[...,3]/255
    if match:
        ring=(nd.binary_dilation(hard>0,iterations=10)&~(hard>0))&(a>0.99)
        off=(B[...,:3][ring]-G[ring]).mean(0)   # global colour offset
        G=G+off
    inner=nd.distance_transform_edt(a>0.5)>edge
    bgc=G0[4,4]
    thr=25 if (bgc.max()-bgc.min())<30 else 70
    nearbg=nd.binary_dilation(np.abs(G0-bgc).max(-1)<thr,iterations=3)
    m=m*inner*(~nearbg)
    out=B.copy(); out[...,:3]=B[...,:3]*(1-m[...,None])+G*m[...,None]
    Image.fromarray(np.clip(out,0,255).astype(np.uint8),'RGBA').save(OUTD+out_name)
    return OUTD+out_name
