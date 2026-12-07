# 6차: 캐주얼1 늘어뜨린 손이 길고 벌어져서 손 모양을 새로(알파도 새로) 그림. 로컬 ComfyUI만.
cd /c/Users/rhgks/Documents/Codex/office-v2; PY=/c/Users/rhgks/Documents/Codex/VNCCS33/python/python.exe; T=Source/tools/heroine_master_sprites; W=../office-v2-1080p/CharacterArt/candidates/yujin-outfits-redraw-v002
H="her right hand hanging relaxed at her side, small slender hand, fingers gently curled together close to each other, short neat fingers, fair light skin with soft pale shading, dark olive cardigan sleeve cuff above, brown trousers beside"
for den in 0.6 0.7; do for s in 5 9 13; do
 HEROINE_CFG=$W/cfg/yujin_casual.json PYTHONUTF8=1 timeout 600 $PY -s $T/hand_fix.py $W/base_2048/yujin_casual_pose01.png $W/hands6/c1_d${den}_s$s.png 590,1525,778,1720 "$H" $den $s --line=0.3 --newalpha 2>&1 | tail -1
done; done
# 6차-2: 위 결과도 손가락이 길어(윤곽이 고정됨) shorten_hand.py(SY=0.74 SX=0.72)로 줄인 뒤 가볍게 다시 그려 선 정리.
H2="her right hand hanging relaxed at her side, small hand, fingers gently curled together, neat short fingers, fair light skin with soft pale shading"
for s in 5 9 13; do HEROINE_CFG=$W/cfg/yujin_casual.json PYTHONUTF8=1 timeout 600 $PY -s $T/hand_fix.py $W/hands6/c1_short2.png $W/hands6/c1s_d0.4_s$s.png 600,1525,775,1680 "$H2" 0.4 $s --line=0.6 2>&1 | tail -1; done
# 6차-3(사용자: "반대편에 비해 너무 짜리몽땅"): 길이는 그대로(SY=1.0)·손가락만 모음(SX=0.75), 5차 베이스(_round5)에서 다시.
H3="her right hand hanging relaxed at her side, slender hand, fingers gently curled together, natural finger length, fair light skin with soft pale shading"
for s in 5 9 13; do HEROINE_CFG=$W/cfg/yujin_casual.json PYTHONUTF8=1 timeout 600 $PY -s $T/hand_fix.py $W/hands6/c1_len_1.0.png $W/hands6/c1L_d0.4_s$s.png 600,1525,775,1720 "$H3" 0.4 $s --line=0.6 2>&1 | tail -1; done
