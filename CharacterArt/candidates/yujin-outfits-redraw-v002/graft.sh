# 사용: sh graft.sh <세트(예: casual_pose01)> <shift dx,dy> <표정...>  (teary는 sad 복사)
cd /c/Users/rhgks/Documents/Codex/office-v2-1080p; P=/c/Users/rhgks/Documents/Codex/VNCCS33/python/python.exe; D=CharacterArt/candidates/yujin-outfits-redraw-v002; T=/c/Users/rhgks/Documents/Codex/office-v2/Source/tools/heroine_master_sprites; FS=CharacterArt/candidates/heroine-office-v3-v001/face_src/yujin
n=$1; sh=$2; shift 2; mkdir -p $D/graft_2048 $D/logs
for e in "$@"; do
  if [ $e = teary ]; then cp $D/graft_2048/yujin_${n}_sad.png $D/graft_2048/yujin_${n}_teary.png; echo "shift ${sh%,*} ${sh#*,} match 0 saved yujin_${n}_teary.png  yujin_${n}_teary" >> $D/graft_log.txt; continue; fi
  HEROINE_CFG=$T/configs/yujin_v2.json PYTHONUTF8=1 timeout 600 $P -s Source/tools/face_graft_fixed.py $D/base_2048/yujin_$n.png $FS/$e.png $D/graft_2048/yujin_${n}_$e.png --shape --shift=$sh ${CUT:+--cut=$CUT} > $D/logs/g_${n}_$e.log 2>&1
  echo "$(grep '^shift' $D/logs/g_${n}_$e.log) saved yujin_${n}_$e.png  yujin_${n}_$e" >> $D/graft_log.txt; tail -1 $D/logs/g_${n}_$e.log
done
