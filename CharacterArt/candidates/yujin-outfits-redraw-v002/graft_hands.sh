# 손 바꾼 베이스로 28장 얼굴 다시 붙이기(같은 shift). 로컬 실행만.
D=/c/Users/rhgks/Documents/Codex/office-v2-1080p/CharacterArt/candidates/yujin-outfits-redraw-v002; cd $D
sh graft.sh casual_pose01 1,-4 blush neutral sad serious smile surprise teary
CUT=740,290,935,575 sh graft.sh casual_pose02 -2,-4 blush neutral sad serious smile surprise
sh graft.sh home_pose01 0,5 blush neutral sad serious smile surprise
sh graft.sh home_pose02 -3,-6 blush neutral sad serious smile surprise
sh graft.sh winter_pose01 -5,-8 blush neutral smile
