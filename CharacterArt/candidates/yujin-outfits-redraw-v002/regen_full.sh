# 5차(사용자: "현재 옷 포즈 얼굴 그대로 전체 다시 그려봐, 손이 너무 이상함"): 지금 베이스를 안내로 전신을 한 장으로 다시 그림. 로컬 ComfyUI만.
cd /c/Users/rhgks/Documents/Codex/office-v2; PY=/c/Users/rhgks/Documents/Codex/VNCCS33/python/python.exe; T=Source/tools/heroine_master_sprites; W=../office-v2-1080p/CharacterArt/candidates/yujin-outfits-redraw-v002
F="facing the viewer, front view, head straight, calm gentle expression"
CO="sage olive green chunky cable-knit cardigan with dark brown buttons over a white collared blouse, no lanyard, loose beige wide-leg trousers, brown leather loafers"
HO="oversized soft pale lavender hooded sweatshirt hoodie with a front kangaroo pocket and white drawstrings, no lanyard, dark charcoal grey jogger sweatpants with ribbed ankle cuffs, cream fluffy slippers"
WO="long knee-length charcoal grey wool overcoat with wide notched lapels and long charcoal sleeves covering her arms, worn open, underneath her office clothes: cream cable-knit cardigan over a white blouse, dark lanyard with white ID card, charcoal pencil skirt, sheer black pantyhose, black heels, beige knit scarf"
run() { # set cfg ipa outfit pose
 for den in 0.55 0.65; do for s in 7 23; do
  HEROINE_CFG=$2 PYTHONUTF8=1 timeout 900 $PY -s $W/regen_pose_hands.py $W/base_2048/yujin_$1.png $W/regen_full/$1_d${den}_s$s.png "$F, $5" $den $s --res=1344 --line=0.5 --ipa=$3 --outfit="$4" 2>&1 | tail -1
 done; done; }
run casual_pose01 $W/cfg/yujin_casual.json 0.55 "$CO" "standing, her left hand holding a plain white mug at waist height, right arm relaxed at her side with the hand hanging naturally"
run casual_pose02 $W/cfg/yujin_casual.json 0.55 "$CO" "standing, her right hand lifted lightly holding the rim of her glasses, left arm relaxed at her side with the hand hanging naturally"
run home_pose01 $W/cfg/yujin_home.json 0.55 "$HO" "standing straight, both arms relaxed slightly away from her body, hands hanging naturally"
run home_pose02 $W/cfg/yujin_home.json 0.55 "$HO" "standing, both hands lightly clasped together in front of her stomach"
run winter_pose01 $T/configs/yujin_v2.json 0.35 "$WO" "standing, both hands lightly clasped together in front of her, wearing a long winter coat open over her office clothes"
