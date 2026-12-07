# 원래 게임판(업무복 안내 이미지) 손 픽셀을 v002 베이스로 옮겨 붙인다. 로컬 파일만 읽고 씀.
# 사용: paste_hand.py spec.json  (spec: {"base":..., "out":..., "ops":[{src, src_poly, dx, dy, rot, flip, erase_poly, keep_poly, feather}]})
#  src_poly: 원본에서 가져올 손(원본 좌표) / erase_poly: 베이스에서 지울 옛 손(투명화) / keep_poly: 맨 위로 되살릴 베이스 영역(소매 등)
import sys, json, os
from PIL import Image, ImageDraw, ImageFilter, ImageChops
spec = json.load(open(sys.argv[1], encoding="utf-8"))
if os.path.exists(spec["out"]) and not spec.get("overwrite"): sys.exit("이미 있음: " + spec["out"])
base = Image.open(spec["base"]).convert("RGBA"); orig = base.copy(); cur = base.copy()
def pmask(size, polys, feather=0):
    m = Image.new("L", size, 0); d = ImageDraw.Draw(m)
    for p in polys: d.polygon([tuple(p[i:i+2]) for i in range(0, len(p), 2)], fill=255)
    return m.filter(ImageFilter.GaussianBlur(feather)) if feather else m
import numpy as np, cv2
def skin(im):
    a=np.asarray(im).astype(int); R,G,B,A=a[...,0],a[...,1],a[...,2],a[...,3]
    return (R>140)&(R-B>=28)&(R-G>=14)&(A>0)
newA=np.zeros((base.height,base.width),np.uint8); keepA=newA.copy()
for op in spec["ops"]:
    if op.get("inpaint_poly"):  # 옛 손가락(살색) 자리를 주변 옷 색으로 메움
        pm=np.asarray(pmask(cur.size, op["inpaint_poly"]))>0
        mk=(pm&(skin(cur) if not op.get("inpaint_all") else True)).astype(np.uint8)*255
        d=op.get("dil",5); mk=cv2.dilate(mk,np.ones((2*d+1,2*d+1),np.uint8)); mk[~pm]=0
        arr=np.asarray(cur).copy(); rgb=cv2.inpaint(np.ascontiguousarray(arr[...,:3]),mk,op.get("rad",9),cv2.INPAINT_TELEA)
        arr[...,:3]=rgb; cur=Image.fromarray(arr,"RGBA")
        if op.get("debug"): Image.fromarray(mk).save(spec["out"].replace(".png","_mask.png"))
    if op.get("erase_poly"):
        em = pmask(cur.size, op["erase_poly"]); a = cur.getchannel("A"); cur.putalpha(ImageChops.subtract(a, em))
    if op.get("src"):
        src = Image.open(op["src"]).convert("RGBA")
        m = pmask(src.size, op["src_poly"], op.get("feather", 0.8))
        if op.get("src_skin"):  # 원본 배경 없이 손(살색+윤곽)만
            a=np.asarray(src).astype(int); sk=((a[...,0]>120)&(a[...,0]-a[...,1]>=op.get("rg",24))&(a[...,3]>0)).astype(np.uint8)*255
            sk=cv2.morphologyEx(sk,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); sk=cv2.morphologyEx(sk,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); sk=cv2.dilate(sk,np.ones((7,7),np.uint8))
            m=ImageChops.multiply(m, Image.fromarray(sk).filter(ImageFilter.GaussianBlur(1)))
        if op.get("gain"):  # 밝기·색 맞춤(손 그늘 차이)
            g=op["gain"]; arr=np.asarray(src).astype(float); arr[...,:3]=np.clip(arr[...,:3]*np.array(g),0,255); src=Image.fromarray(arr.astype(np.uint8),"RGBA")
        lay = Image.new("RGBA", src.size, (0,0,0,0)); lay.paste(src, (0,0), m)
        bb = m.getbbox(); cx, cy = (bb[0]+bb[2])/2, (bb[1]+bb[3])/2
        if op.get("flip"): lay = lay.transpose(Image.FLIP_LEFT_RIGHT); cx = src.width - cx
        if op.get("scale", 1) != 1:
            s = op["scale"]; lay = lay.resize((int(lay.width*s), int(lay.height*s)), Image.LANCZOS); cx, cy = cx*s, cy*s
        if op.get("rot"): lay = lay.rotate(op["rot"], resample=Image.BICUBIC, center=(cx, cy))
        tx = op.get("cx", cx + op.get("dx", 0)) - cx; ty = op.get("cy", cy + op.get("dy", 0)) - cy
        canvas = Image.new("RGBA", cur.size, (0,0,0,0)); canvas.alpha_composite(lay, (int(round(tx)), int(round(ty))) if tx >= 0 and ty >= 0 else (0,0)) if tx >= 0 and ty >= 0 else canvas.paste(lay, (int(round(tx)), int(round(ty))), lay)
        newA=np.maximum(newA,np.asarray(canvas.getchannel("A")))
        if op.get("under"): cur = Image.alpha_composite(canvas, cur)
        else: cur.alpha_composite(canvas)
    if op.get("keep_poly"):
        km = pmask(cur.size, op["keep_poly"], op.get("keep_feather", 0.8)); keepA=np.maximum(keepA,np.asarray(km)); cur.paste(orig, (0,0), ImageChops.multiply(km, orig.getchannel("A")))
if spec.get("fixmask"):  # 옛 손을 메운 자리(새 손·keep 제외) -> cloth_fix용 마스크
    fm=np.zeros((cur.height,cur.width),np.uint8)
    for op in spec["ops"]:
        if op.get("inpaint_poly"):
            pm=np.asarray(pmask(cur.size, op["inpaint_poly"]))>0; mk=(pm&(skin(orig) if not op.get("inpaint_all") else True)).astype(np.uint8)*255
            d=op.get("dil",5)+4; mk=cv2.dilate(mk,np.ones((2*d+1,2*d+1),np.uint8)); mk[~pm]=0; fm|=mk
    prot=cv2.dilate(((newA>60)|(keepA>60)).astype(np.uint8),np.ones((5,5),np.uint8))>0
    fm[prot]=0; fm[np.asarray(cur.getchannel("A"))<128]=0
    Image.fromarray(fm).save(spec["fixmask"])
cur.save(spec["out"]); print("saved", spec["out"])
