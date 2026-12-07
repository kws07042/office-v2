# v002 손 다시 그리기(사용자: "손들이 다 맘에 안 듦"). hand_fix.py, 로컬 ComfyUI만. 시드 2개씩 -> hands/<세트>_s<시드>.png
cd /c/Users/rhgks/Documents/Codex/office-v2; PY=/c/Users/rhgks/Documents/Codex/VNCCS33/python/python.exe; T=Source/tools/heroine_master_sprites; W=../office-v2-1080p/CharacterArt/candidates/yujin-outfits-redraw-v002
REL="relaxed natural hand, fingers gently together and softly curled, slender graceful fingers, five fingers, small fingernails, soft anime style"
fix() { # set seed "ell|desc" ...
 n=$1; s=$2; shift 2; cur=$W/base_2048/yujin_$n.png; k=0
 for spec in "$@"; do k=$((k+1)); ell=${spec%%|*}; desc=${spec#*|}; o=$W/hands/${n}_s${s}_h$k.png
   HEROINE_CFG=$T/configs/yujin_v2.json PYTHONUTF8=1 timeout 600 $PY -s $T/hand_fix.py $cur $o $ell "$desc" 0.6 $s --line=0.35 --newalpha 2>&1 | tail -1; cur=$o; done
 cp $cur $W/hands/${n}_s$s.png; }
for s in 5 9; do
 fix casual_pose01 $s "560,1460,760,1720|$REL, hanging at her side" "1360,840,1660,1130|hand holding a plain white takeaway coffee cup, fingers together wrapped around the cup, thumb in front, slender fingers, five fingers"
 fix casual_pose02 $s "1300,1450,1560,1700|$REL, hanging at her side" "730,280,950,580|hand lifted to her face lightly pinching the rim of her glasses with thumb and index finger, other fingers softly curled, slender fingers"
 fix home_pose01 $s "350,1390,630,1600|$REL, open palm facing down" "1360,1390,1630,1610|$REL, open palm facing down"
 fix home_pose02 $s "800,1260,1200,1530|both hands gently wrapped around a white mug, fingers together hugging the mug, slender fingers, five fingers each"
 fix winter_pose01 $s "800,1250,1160,1550|both hands lightly clasped together in front of her skirt, one hand resting over the other, fingers together and neat, slender fingers"
done
