# v002: 생활복 새 포즈 2개(같은 옷, 옷 기준=v001 생활복 pose02), 집옷 pose02(비율 맞는 안내), 겨울옷(업무복 위 코트). 로컬 ComfyUI만.
cd /c/Users/rhgks/Documents/Codex/office-v2; PY=/c/Users/rhgks/Documents/Codex/VNCCS33/python/python.exe; T=Source/tools/heroine_master_sprites; W=../office-v2-1080p/CharacterArt/candidates/yujin-outfits-redraw-v002
F="facing the viewer, front view, head straight"
run() { # guide outname outfit pose denoise line cfg
 for s in 7 11 23; do HEROINE_CFG=$7 PYTHONUTF8=1 timeout 900 $PY -s $T/regen_pose.py $W/guide_2048/yujin_$1.png $W/regen_2048/yujin_$2_s$s.png "$F, $4" $5 $s --res=1344 --line=$6 --outfit="$3" 2>&1 | tail -1; done; }
CO="sage olive green chunky cable-knit cardigan with dark brown buttons over a white collared blouse, no lanyard, loose beige wide-leg trousers, brown leather loafers"
HO="oversized soft pale lavender hooded sweatshirt hoodie with a front kangaroo pocket and white drawstrings, no lanyard, dark charcoal grey jogger sweatpants with ribbed ankle cuffs, cream fluffy slippers"
WO="long charcoal grey wool chester coat with notched lapels worn open over her office clothes, cream cable-knit cardigan over a white blouse, dark lanyard with white ID card, charcoal pencil skirt, sheer black pantyhose, black heels, light grey knit scarf around her neck"
CC=$W/cfg/yujin_casual.json; CH=$W/cfg/yujin_home.json; CW=$T/configs/yujin_v2.json
run office_pose01 casual_pose01 "$CO" "standing, her left hand holding a white takeaway coffee cup at waist height, right arm relaxed at her side, calm gentle expression" 0.8 0.3 $CC
run office_pose02 casual_pose02 "$CO" "standing, her right hand lifted adjusting the rim of her glasses, left arm relaxed at her side, calm gentle expression" 0.8 0.3 $CC
run office_pose03 home_pose02 "$HO" "standing, holding a white mug with both hands in front of her stomach, calm gentle expression" 0.8 0.3 $CH
run office_pose03 winter_pose01 "$WO" "standing, both hands lightly clasped in front of her, wearing a long winter coat over her office clothes, calm gentle expression" 0.72 0.35 $CW
