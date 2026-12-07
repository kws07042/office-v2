# 한 장 시트(all_in_one.png)·손 확대(hands_zoom.png)·final_1024/_manifest.json. office-v2-1080p 루트에서 실행.
from PIL import Image, ImageDraw
import os, glob, json, hashlib
import numpy as np
D='CharacterArt/candidates/yujin-outfits-redraw-v002/'; F=D+'final_1024/'; G='Source/game/images/characters/yujin/'
sets=['casual_pose01','casual_pose02','home_pose01','home_pose02','winter_pose01']
ex=['neutral','smile','blush','sad','serious','surprise','teary']
W,H=240,360; L=150
R=Image.new('RGB',(L+W*(len(ex)+1),30+H*len(sets)),(232,232,236)); d=ImageDraw.Draw(R)
d.text((L+4,8),'NOW (game)',fill=(90,90,90))
for i,e in enumerate(ex): d.text((L+W*(i+1)+4,8),'NEW '+e,fill=(160,0,40))
for r,s in enumerate(sets):
    y=30+H*r; d.text((6,y+H//2),s,fill=(0,0,0))
    for c,p in enumerate([G+f'yujin_{s}_neutral.png']+[F+f'yujin_{s}_{e}.png' for e in ex]):
        if not os.path.exists(p): continue
        g=Image.open(p).convert('RGBA'); bg=Image.new('RGBA',g.size,(232,232,236,255) if c else (210,210,214,255)); bg.alpha_composite(g)
        R.paste(bg.convert('RGB').resize((W,H)),(L+W*c,y))
R.save(D+'all_in_one.png')
man={}
for p in sorted(glob.glob(F+'*.png')):
    a=np.array(Image.open(p)); ys=np.nonzero(a[...,3].max(1)>16)[0]
    man[os.path.basename(p)]={'sha256':hashlib.sha256(open(p,'rb').read()).hexdigest(),'top':int(ys.min()),'bottom':int(ys.max())}
json.dump(man,open(F+'_manifest.json','w',encoding='utf-8'),indent=2); print(len(man))
boxes={'casual_pose01':[(260,690,420,880),(680,400,860,580)],'casual_pose02':[(340,110,500,280),(640,720,780,880)],'home_pose01':[(160,680,340,880),(680,680,880,880)],'home_pose02':[(400,620,640,800)],'winter_pose01':[(400,620,640,800)]}
tiles=[]
for s,bs in boxes.items():
    im=Image.open(F+f'yujin_{s}_neutral.png').convert('RGBA')
    for b in bs:
        c=im.crop(b); bg=Image.new('RGBA',c.size,(232,232,236,255)); bg.alpha_composite(c); k=300/max(c.size); tiles.append(bg.convert('RGB').resize((int(c.width*k),int(c.height*k)),Image.LANCZOS))
S=Image.new('RGB',(sum(t.width for t in tiles)+8*len(tiles),300),'white'); x=0
for t in tiles: S.paste(t,(x,0)); x+=t.width+8
S.save(D+'hands_zoom.png'); print(S.size)
