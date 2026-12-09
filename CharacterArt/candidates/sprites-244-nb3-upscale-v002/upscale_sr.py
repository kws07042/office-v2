import sys,time,numpy as np,torch
from PIL import Image
from scipy import ndimage as nd
from spandrel import ModelLoader
torch.set_num_threads(4)
MP='/tmp/claude-0/s/756676976646/scratchpad/model/RealESRGAN_x4plus_anime_6B.pth'
_m=None
def model():
    global _m
    if _m is None:
        sd=torch.load(MP,map_location='cpu',weights_only=True)
        _m=ModelLoader().load_from_state_dict(sd).model.eval()
    return _m
@torch.inference_mode()
def run(img, tile=192, pad=12):
    """img float32 HxWx3 in 0..1 -> 4x"""
    m=model(); H,W,_=img.shape; out=np.zeros((H*4,W*4,3),np.float32)
    for y in range(0,H,tile):
        for x in range(0,W,tile):
            y0,x0=max(0,y-pad),max(0,x-pad); y1,x1=min(H,y+tile+pad),min(W,x+tile+pad)
            t=torch.from_numpy(img[y0:y1,x0:x1].transpose(2,0,1)[None].copy())
            o=m(t)[0].clamp(0,1).numpy().transpose(1,2,0)
            ty,tx=(y-y0)*4,(x-x0)*4; h=min(tile,H-y)*4; w=min(tile,W-x)*4
            out[y*4:y*4+h,x*4:x*4+w]=o[ty:ty+h,tx:tx+w]
    return out
def upscale_rgba(p, pre=0.5, out_size=(1024,1536)):
    im=Image.open(p).convert('RGBA'); a=np.asarray(im).astype(np.float32)/255
    A=a[...,3]
    # fill transparent RGB with nearest visible colour so edges don't pull in junk
    idx=nd.distance_transform_edt(A<0.02,return_distances=False,return_indices=True)
    rgb=a[...,:3][idx[0],idx[1]]
    W,H=im.size; w,h=int(W*pre),int(H*pre)
    small=lambda x: np.asarray(Image.fromarray((x*255).astype(np.uint8)).resize((w,h),Image.LANCZOS)).astype(np.float32)/255
    rs=small(rgb); As=small(np.repeat(A[...,None],3,-1))
    R=run(rs); Al=run(As).mean(-1)
    big=Image.fromarray(np.dstack([(R*255).round(),(Al*255).round()]).astype(np.uint8),'RGBA')
    return big.resize(out_size,Image.LANCZOS)
if __name__=='__main__':
    t=time.time(); r=upscale_rgba(sys.argv[1],float(sys.argv[3])); r.save(sys.argv[2]); print('sec',round(time.time()-t,1))
