# home_pose02·winter_pose01 모은 손: 옮겨 붙인 주먹 모양을 lineart로 지키며 주변과 한 번에 다시 그려 이음새·손목·색을 맞춤. 로컬 ComfyUI만.
cd /c/Users/rhgks/Documents/Codex/office-v2; PY=/c/Users/rhgks/Documents/Codex/VNCCS33/python/python.exe; T=Source/tools/heroine_master_sprites; W=../office-v2-1080p/CharacterArt/candidates/yujin-outfits-redraw-v002
H="both hands lightly clasped together in front of her, two loose relaxed fists touching at the knuckles, slender wrists coming out of the ribbed sleeve cuffs, neat small fingers"
for den in 0.45 0.55; do for s in 5 9; do
 HEROINE_CFG=$W/cfg/yujin_home.json PYTHONUTF8=1 timeout 600 $PY -s $T/hand_fix.py $W/base_2048/yujin_home_pose02.png $W/hands3/home_d${den}_s$s.png 860,1285,1200,1490 "$H, pale lavender hoodie sleeves, dark charcoal jogger pants below" $den $s --line=0.6 2>&1 | tail -1
 HEROINE_CFG=$T/configs/yujin_v2.json PYTHONUTF8=1 timeout 600 $PY -s $T/hand_fix.py $W/base_2048/yujin_winter_pose01.png $W/hands3/winter_d${den}_s$s.png 840,1330,1200,1540 "$H, cream knit cardigan cuffs under charcoal coat sleeves, black skirt below" $den $s --line=0.6 2>&1 | tail -1
done; done
