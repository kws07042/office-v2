# 베이스 → 얼굴 28장 → 마무리 4단계 → 이음새 정리 → 시트. 로컬 실행만.
D=/c/Users/rhgks/Documents/Codex/office-v2-1080p/CharacterArt/candidates/yujin-outfits-redraw-v002
sh $D/graft_hands.sh
cd /c/Users/rhgks/Documents/Codex/office-v2-1080p; P=/c/Users/rhgks/Documents/Codex/VNCCS33/python/python.exe; R=CharacterArt/candidates/yujin-outfits-redraw-v002; S=Source/tools
rm -rf $R/fin_1024 $R/tu_1024 $R/edge_1024 $R/final_1024
$P -s $S/ria_v2_outfits_finish.py $R/graft_2048 $R/graft_log.txt $R/fin_1024 2>&1 | tail -1 && $P -s $S/ria_v2_outfits_touchup.py $R/fin_1024 $R/tu_1024 | tail -1 && $P -s $S/hair_edge_clean.py $R/edge_1024 $R/tu_1024/*.png | tail -1 && $P -s $S/hair_rim_fix.py $R/final_1024 $R/edge_1024/*.png | tail -1
$P -I $R/seam_fix_1024.py $R | tail -1; $P -I $R/make_sheet.py; wc -l $R/graft_log.txt
