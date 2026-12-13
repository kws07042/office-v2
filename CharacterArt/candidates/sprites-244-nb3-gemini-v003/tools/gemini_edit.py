import os,sys,json,base64,glob,time,concurrent.futures as cf,urllib.request
GEM='/tmp/claude-0/s/756676976646/scratchpad/qa2/gem/'
OUT='/tmp/claude-0/s/756676976646/scratchpad/genai/out/'
MODEL=sys.argv[1] if len(sys.argv)>1 else 'gemini-3-pro-image'
NCAND=int(sys.argv[2]) if len(sys.argv)>2 else 2
ONLY=sys.argv[3].split(',') if len(sys.argv)>3 else None
RULES="""Edit the FIRST attached image (a character sprite).{ref}

Rules:
- Change ONLY the fix described below. Keep everything else exactly the same: face shape, hair, glasses, clothes, hands, pose, colors, line style, lighting.
- Keep the same 2:3 portrait canvas, framing, position and scale. Do not crop, zoom or move the character.
- Keep the background the exact same flat solid color as the input, with no shadow, gradient or texture.
- Keep the same anime cel-shading style and line weight.

Fix: {fix}"""
REFTXT=" The second attached image is only a reference for the shape of one detail. Do not copy anything else from it (not the hair, face or colors)."
FIX={
'1':"Make both eyes fully closed in a happy laugh. Draw each eye as one clean curved lash line (an upside-down U) with a few short lashes at the outer corner, like the reference. No iris, pupil, eye white or highlight may be visible. Keep the glasses, blush and open-mouth grin.",
'2':"On her winking eye (image right), remove the grey and white blob at the outer corner so the eye is one clean closed curved lash line, like the reference. Keep the other eye and the smile as they are.",
'3':"Replace the smiling mouth with a small open surprised \"o\" mouth, like the reference. Remove the doubled pale lip. Keep the eyes as they are.",
'4':"Add tears: small clear tears welling on both lower eyelids and one thin tear streak on each cheek, with a tiny white highlight. Clean lines only, no speckles or dots. Keep the sad expression.",
'5':"Make the iris of the eye on the image's right the same warm brown as her other eye, like the reference. Change nothing else.",
'6':"On the hair at the image's right side, remove the pale lavender-grey edge highlight so those strands stay deep black with only a subtle blue-violet sheen, matching the rest of her hair.",
'7':"Repaint the washed-out pinkish-white hair next to the jacket on the image's left in the same deep crimson red, with the same shading as the rest of her hair.",
}
def b64(p): return base64.b64encode(open(p,'rb').read()).decode()
def job(path,c):
    f=os.path.basename(path); n=f[:2]; k=f.split('_')[1][3:]
    out=f'{OUT}{n}_c{c}.png'
    if os.path.exists(out): return f'{f} c{c} exists'
    ref=os.path.join(os.path.dirname(path),f'{n}_ref.png')
    parts=[{"text":RULES.format(ref=REFTXT if os.path.exists(ref) else '',fix=FIX[k])},{"inline_data":{"mime_type":"image/png","data":b64(path)}}]
    if os.path.exists(ref): parts.append({"inline_data":{"mime_type":"image/png","data":b64(ref)}})
    body={"contents":[{"parts":parts}],"generationConfig":{"responseModalities":["IMAGE"],"imageConfig":{"aspectRatio":"2:3","imageSize":"2K"}}}
    for attempt in range(3):
        try:
            req=urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent',data=json.dumps(body).encode(),headers={'Content-Type':'application/json','x-goog-api-key':'dummy'})
            r=json.load(urllib.request.urlopen(req,timeout=300))
            for p in r['candidates'][0]['content']['parts']:
                d=p.get('inlineData') or p.get('inline_data')
                if d: open(out,'wb').write(base64.b64decode(d['data'])); return f'{f} c{c} ok'
            return f'{f} c{c} NOIMG {json.dumps(r)[:300]}'
        except Exception as e:
            err=getattr(e,'read',lambda:b'')().decode()[:300]; time.sleep(10*(attempt+1)); last=f'{e} {err}'
    return f'{f} c{c} FAIL {last}'
paths=sorted(p for p in glob.glob(GEM+'*/*.png') if '_fix' in p)
if ONLY: paths=[p for p in paths if os.path.basename(p)[:2] in ONLY]
with cf.ThreadPoolExecutor(4) as ex:
    for res in ex.map(lambda a:job(*a),[(p,c) for p in paths for c in range(1,NCAND+1)]): print(res,flush=True)
