# z.sh 앞이름 화질 크기 '코드' ... : 여러 장을 두 묶음으로 동시에 찍는다
cd /home/user/w; T=$1; export Q=$2 SZ=$3; shift 3; rm -f $T[1-9].jpg; a=(); i=1; for c in "$@"; do a+=("$T$i.jpg" "$c"); i=$((i+1)); done; n=$(( (${#a[@]}+3)/4*2 )); timeout 178 python3 u.py "${a[@]:0:$n}" & [ ${#a[@]} -gt $n ] && timeout 178 python3 u.py "${a[@]:$n}" & wait; bash m.sh $T.jpg $(ls $T[1-9].jpg)
