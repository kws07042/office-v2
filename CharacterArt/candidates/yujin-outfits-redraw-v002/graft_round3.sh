# 4차: 손 고친 4세트만 얼굴 다시 붙이고 전체 마무리·시트. 로컬 실행만.
D=/c/Users/rhgks/Documents/Codex/office-v2-1080p/CharacterArt/candidates/yujin-outfits-redraw-v002; cd $D
sh graft.sh casual_pose01 1,-4 blush neutral sad serious smile surprise teary
CUT=740,290,935,575 sh graft.sh casual_pose02 -2,-4 blush neutral sad serious smile surprise
sh graft.sh home_pose01 0,5 blush neutral sad serious smile surprise
sh graft.sh winter_pose01 -5,-8 blush neutral smile
cd /c/Users/rhgks/Documents/Codex/office-v2-1080p; P=/c/Users/rhgks/Documents/Codex/VNCCS33/python/python.exe; R=CharacterArt/candidates/yujin-outfits-redraw-v002; S=Source/tools
rm -rf $R/fin_1024 $R/tu_1024 $R/edge_1024 $R/final_1024
$P -s $S/ria_v2_outfits_finish.py $R/graft_2048 $R/graft_log.txt $R/fin_1024 2>&1 | tail -1 && $P -s $S/ria_v2_outfits_touchup.py $R/fin_1024 $R/tu_1024 | tail -1 && $P -s $S/hair_edge_clean.py $R/edge_1024 $R/tu_1024/*.png | tail -1 && $P -s $S/hair_rim_fix.py $R/final_1024 $R/edge_1024/*.png | tail -1
$P -I $R/seam_fix_1024.py $R | tail -1; $P -I $R/make_sheet.py; $P -I $R/hand_qa_sheet.py; wc -l $R/graft_log.txt; ls $R/final_1024 | wc -l
