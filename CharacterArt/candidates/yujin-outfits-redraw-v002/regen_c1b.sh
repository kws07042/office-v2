# 5차 보강: 캐주얼1 늘어뜨린 손이 어둡고 길어서 노이즈를 올리고 선 제어를 낮춰 다시 그림. 로컬 ComfyUI만.
cd /c/Users/rhgks/Documents/Codex/office-v2; PY=/c/Users/rhgks/Documents/Codex/VNCCS33/python/python.exe; W=../office-v2-1080p/CharacterArt/candidates/yujin-outfits-redraw-v002
F="facing the viewer, front view, head straight, calm gentle expression"
CO="sage olive green chunky cable-knit cardigan with dark brown buttons over a white collared blouse, no lanyard, loose beige wide-leg trousers, brown leather loafers"
P="standing, her left hand holding a plain white mug at waist height with fingers through the handle, right arm relaxed at her side with a small fair-skinned hand, fingers loosely curled"
for den in 0.7 0.8; do for s in 7 23 41; do
 HEROINE_CFG=$W/cfg/yujin_casual.json PYTHONUTF8=1 timeout 900 $PY -s $W/regen_pose_hands.py $W/base_2048/yujin_casual_pose01.png $W/regen_full/casual_pose01_b_d${den}_s$s.png "$F, $P" $den $s --res=1344 --line=0.35 --ipa=0.55 --outfit="$CO" 2>&1 | tail -1
done; done
