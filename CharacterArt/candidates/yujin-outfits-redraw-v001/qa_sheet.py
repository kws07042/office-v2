"""final_1024 검수 시트: 위는 얼굴 확대(밝은 배경), 아래는 전신(어두운 배경). 사용: python qa_sheet.py <패턴> <out.png>"""
import sys, glob
from PIL import Image, ImageDraw
fs = sorted(glob.glob('final_1024/' + sys.argv[1]))
W = 260; R = Image.new('RGB', (W * len(fs), 260 + 420 + 16), (240, 240, 244))
for k, p in enumerate(fs):
    g = Image.open(p).convert('RGBA')
    lt = Image.new('RGBA', g.size, (236, 236, 240, 255)); lt.alpha_composite(g)
    dk = Image.new('RGBA', g.size, (40, 38, 48, 255)); dk.alpha_composite(g)
    R.paste(lt.convert('RGB').crop((382, 90, 642, 350)), (W * k, 16))
    R.paste(dk.convert('RGB').resize((280, 420)).crop((10, 0, 270, 420)), (W * k, 276))
    ImageDraw.Draw(R).text((W * k + 3, 2), __import__('os').path.basename(p)[6:-4], fill=(0, 0, 0))
R.save(sys.argv[2]); print(len(fs))
