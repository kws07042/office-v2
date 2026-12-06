# 유진 생활복(색 통일·pose02 팔 수정)·집옷(편한 옷)·겨울옷 다시 그리기. 로컬 ComfyUI(127.0.0.1)만 쓴다.
cd /c/Users/rhgks/Documents/Codex/office-v2; PY=/c/Users/rhgks/Documents/Codex/VNCCS33/python/python.exe; T=Source/tools/heroine_master_sprites; W=../office-v2-1080p/CharacterArt/candidates/yujin-outfits-redraw-v001
F="facing the viewer, front view, head straight"
run() { # set outfit pose denoise line
 for s in 7 11; do HEROINE_CFG=$T/configs/yujin_v2.json PYTHONUTF8=1 timeout 900 $PY -s $T/regen_pose.py $W/guide_2048/yujin_$1.png $W/regen_2048/yujin_$1_s$s.png "$F, $3" $4 $s --res=1344 --line=$5 --outfit="$2" 2>&1 | tail -1; done; }
CO="sage olive green chunky cable-knit cardigan with dark brown buttons over a white collared blouse, loose beige wide-leg trousers, brown leather loafers"
HO="oversized soft dusty lavender hooded sweatshirt hoodie with a front kangaroo pocket and drawstrings, loose light heather grey jogger sweatpants with ribbed ankle cuffs, cream fluffy slippers"
WO="knee-length soft ivory white wool coat with a wide shawl collar worn open, cream turtleneck knit sweater, mid-length camel brown pleated skirt, dark brown opaque tights, brown leather ankle boots, light grey knit scarf loosely around her neck"
run casual_pose01 "$CO, beige canvas tote bag" "standing straight, a beige canvas tote bag hanging from her right shoulder, both arms relaxed slightly away from her body, open hands with five fingers each, calm gentle expression" 0.65 0.5
run casual_pose02 "$CO" "standing straight, her right arm bent holding a closed sketchbook against her stomach with her right hand, left arm relaxed slightly away from her body, open left hand with five fingers, exactly two arms, calm gentle expression" 0.72 0.4
run home_pose01 "$HO" "standing straight, both arms relaxed slightly away from her body, open hands with five fingers each, calm gentle expression" 0.8 0.3
run home_pose02 "$HO" "standing straight, hugging a soft cream cushion pillow to her chest with both arms, calm gentle expression" 0.8 0.3
run winter_pose01 "$WO" "standing straight, both arms relaxed slightly away from her body, open hands with five fingers each, calm gentle expression" 0.75 0.4
