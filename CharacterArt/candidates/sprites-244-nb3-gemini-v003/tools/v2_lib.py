import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0,'/tmp/claude-0/s/756676976646/scratchpad/qa2')
from paths import final
AL='/tmp/claude-0/s/756676976646/scratchpad/genai/al/'
OUT='/tmp/claude-0/s/756676976646/scratchpad/v2/out/'
def rgba(rel): return np.asarray(Image.open(final(rel)).convert('RGBA')).astype(np.float32)
def gen(n,c): return np.asarray(Image.open(AL+f'{n}_{c}.png').convert('RGB')).astype(np.float32)
def lum(x): return x[...,:3]@np.array([.299,.587,.114],np.float32)
def ell(shape,cx,cy,rx,ry):
    y,x=np.mgrid[:shape[0],:shape[1]]; return (((x-cx)/rx)**2+((y-cy)/ry)**2<=1)
def colormatch(G,O,src_mask,ref_mask):
    """2-point per-channel map: G's 3rd pct and median in src_mask -> O's in ref_mask."""
    out=G.copy()
    for ch in range(3):
        g=G[...,ch][src_mask]; o=O[...,ch][ref_mask]
        g1,g2=np.percentile(g,[3,60]); o1,o2=np.percentile(o,[3,60])
        k=(o2-o1)/max(g2-g1,1); out[...,ch]=(G[...,ch]-g1)*k+o1
    return np.clip(out,0,255)
def blend(B,G,mask,sigma=1.2):
    m=nd.gaussian_filter(mask.astype(np.float32),sigma); m=np.clip(m*1.0,0,1)*(B[...,3]>250)
    out=B.copy(); out[...,:3]=B[...,:3]*(1-m[...,None])+G*m[...,None]; return out
def save(A,name): Image.fromarray(np.clip(A,0,255).astype(np.uint8),'RGBA').save(OUT+name)
