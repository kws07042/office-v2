# 2차: 집옷 색 통일용 시드 추가, 겨울옷은 더프코트가 다시 나와 denoise를 올리고 선 안내를 낮춤.
cd /c/Users/rhgks/Documents/Codex/office-v2; PY=/c/Users/rhgks/Documents/Codex/VNCCS33/python/python.exe; T=Source/tools/heroine_master_sprites; W=../office-v2-1080p/CharacterArt/candidates/yujin-outfits-redraw-v001
F="facing the viewer, front view, head straight"
run() { # set outfit pose denoise line seeds...
 set1=$1; o=$2; p=$3; d=$4; l=$5; shift 5
 for s in "$@"; do HEROINE_CFG=$T/configs/yujin_v2.json PYTHONUTF8=1 timeout 900 $PY -s $T/regen_pose.py $W/guide_2048/yujin_$set1.png $W/regen_2048/yujin_${set1}_d${d}_s$s.png "$F, $p" $d $s --res=1344 --line=$l --outfit="$o" 2>&1 | tail -1; done; }
HO="oversized soft pale lavender hooded sweatshirt hoodie with a front kangaroo pocket and white drawstrings, loose light heather grey jogger sweatpants with ribbed ankle cuffs, cream fluffy slippers"
WO="knee-length plain ivory white wool wrap coat with a wide shawl collar and a tied waist belt, no toggles, no hood, cream turtleneck knit sweater, mid-length camel brown pleated skirt, dark brown opaque tights, brown leather ankle boots, light grey knit scarf"
run home_pose02 "$HO" "standing straight, hugging a soft cream cushion pillow to her chest with both arms, calm gentle expression" 0.8 0.3 23 31 41
run home_pose01 "$HO" "standing straight, both arms relaxed slightly away from her body, open hands with five fingers each, calm gentle expression" 0.8 0.3 23 31
run winter_pose01 "$WO" "standing straight, both arms relaxed slightly away from her body, open hands with five fingers each, calm gentle expression" 0.88 0.25 7 11 23
