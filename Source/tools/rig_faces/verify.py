# 몸 입상 + 얼굴 파츠를 다시 합쳐 원래 리그 프레임(절반 크기)과 얼마나 같은지 잰다.
import sys,json,numpy as np
from PIL import Image
FR,G,who=sys.argv[1:4]
meta=json.load(open(G+'/images/characters/RIG_PARTS.json'))['poses']
worst=0
for key,rec in meta.items():
    if not key.startswith(who+'_'): continue
    op=key[len(who)+1:]
    body=Image.open(f'{G}/images/characters/{who}/rig/{key}_body.png')
    x,y=rec['box'][:2]
    for name in ['smile','laugh','surprise','neutral_blink','neutral_talk2','sad_talk1','blush_blink1']:
        e=name.split('_')[0]
        im=body.copy()
        im.alpha_composite(Image.open(f'{G}/images/characters/{who}/rig/face/{key}_{e}.png'),(x,y))
        if '_' in name:
            im.alpha_composite(Image.open(f'{G}/images/characters/{who}/rig/face/{key}_{name}.png'),(x,y))
        ref=Image.open(f'{FR}/{op}_{name}.png').convert('RGBa').resize((1040,1560),Image.LANCZOS).convert('RGBA')
        a=np.asarray(im).astype(int); b=np.asarray(ref).astype(int)
        d=np.abs(a-b).max(axis=2); m=(np.asarray(body)[...,3]>=250)
        worst=max(worst,int(d[m].max())); 
    print(key,'max diff in opaque area', int(d[m].max()), 'p99.9', float(np.percentile(d[m],99.9)))
print('worst',worst)
