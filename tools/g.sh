# 두 묶음으로 나누어 동시에
cd /home/user/w; T=$1; shift; rm -f $T[1-9].jpg; n=$(( ($#+3)/4*2 )); timeout 110 python3 u.py "${@:1:$n}" & timeout 110 python3 u.py "${@:$((n+1))}" & wait; bash m.sh $T.jpg $(ls $T[1-9].jpg)
