# 손만 확대 검수 시트: 최종 1024 중립, 손마다 3배(밝은 배경), 9칸. office-v2-1080p 루트에서 실행.
from PIL import Image, ImageDraw
F='CharacterArt/candidates/yujin-outfits-redraw-v002/final_1024/'
H=[("casual01 hanging",'casual_pose01',(270,720,400,880)),("casual01 mug",'casual_pose01',(680,410,850,570)),
   ("casual02 glasses",'casual_pose02',(370,120,480,260)),("casual02 hanging",'casual_pose02',(640,720,780,870)),
   ("home01 left",'home_pose01',(160,690,320,860)),("home01 right",'home_pose01',(680,700,860,870)),
   ("home02 clasped",'home_pose02',(420,630,620,770)),("winter clasped",'winter_pose01',(410,650,610,790))]
K=3; tiles=[]
for lab,n,b in H:
    c=Image.open(F+f'yujin_{n}_neutral.png').convert('RGBA').crop(b); bg=Image.new('RGBA',c.size,(236,236,240,255)); bg.alpha_composite(c)
    t=bg.convert('RGB').resize((c.width*K,c.height*K),Image.LANCZOS); ImageDraw.Draw(t).text((6,6),lab,fill=(170,0,40)); tiles.append(t)
cols=4; cw=max(t.width for t in tiles); rh=[max(t.height for t in tiles[i:i+cols]) for i in range(0,len(tiles),cols)]
S=Image.new('RGB',(cols*(cw+10),sum(rh)+10*len(rh)),'white'); y=0
for r in range(len(rh)):
    for c in range(cols):
        i=r*cols+c
        if i<len(tiles): S.paste(tiles[i],(c*(cw+10),y))
    y+=rh[r]+10
S.save('CharacterArt/candidates/yujin-outfits-redraw-v002/hands_qa_x3.png'); print(S.size)
