cd /c/Users/rhgks/Documents/Codex/office-v2; PY=/c/Users/rhgks/Documents/Codex/VNCCS33/python/python.exe; T=Source/tools/heroine_master_sprites; W=../office-v2-1080p/CharacterArt/candidates/winter-v3-v001
for w in ria yujin seoyun; do
 case $w in
  ria) C=ria_v2; O="cream short trench coat open over a white ribbed knit top, light blue cable-knit scarf, black pencil skirt, sheer brown pantyhose, black heels"; P="facing the viewer, front view, right hand raised beside her face in a small friendly wave with an open palm and five fingers, left arm relaxed at her side, calm gentle expression";;
  yujin) C=yujin_v2; O="camel short cape coat with a dark toggle clasp over a white blouse with cream knit sleeves, brown plaid scarf, dark brown high-waist pencil skirt, sheer brown pantyhose, black ankle-strap heels"; P="facing the viewer, front view, standing straight, both arms relaxed slightly away from her body, open hands with five fingers each, calm gentle expression";;
  seoyun) C=seoyun_v3; O="long navy wool coat open over a lavender blouse, lilac cable-knit scarf, black belted mini skirt, black lace-top thigh-high stockings with garters, black ankle-strap heels"; P="facing the viewer, front view, right index finger lightly touching her lips with the other fingers loosely curled and thumb visible, left arm relaxed at her side, calm teasing expression";;
 esac
 for s in 7 11; do HEROINE_CFG=$T/configs/$C.json $PY -s $T/regen_pose.py $W/guide_2048/${w}_winter_pose01.png $W/regen_2048/${w}_winter_s$s.png "$P" 0.65 $s --res=1344 --outfit="$O" 2>&1 | tail -1; done
done
