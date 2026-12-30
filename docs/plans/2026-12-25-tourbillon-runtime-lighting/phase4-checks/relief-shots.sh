cd /src; export SKY_ENGINE=/build/wf-game/src/engine/wf_game
M="Time of day=2,Camera drift=1,Rings=6,Wheels=6,Base and arms=6,Dial=6,Lighting=1"; F="$M,Metal=2"
s(){ lvl=$1; shift; SKY_LEVEL=$lvl xvfb-run -a -s "-screen 0 1280x720x24 -noreset" python3 wflevels/triple_axis_tourbillon/capture_sky.py "$@" 2>&1 | tail -n 3; }
N=/src/wflevels/triple_axis_tourbillon-standalone.iff; O=/build/x/ship.iff; T=10:08:27.0
s $O "r-old-def=$T,Time of day=2,Camera drift=1" "r-old-night=$T,Time of day=4,Camera drift=1" "r-old-brush=$T,$F" "r-old-paint=$T,$M" &
s $N "r-new-def=$T,Time of day=2,Camera drift=1" "r-new-night=$T,Time of day=4,Camera drift=1" "r-new-brush=$T,$F" "r-new-paint=$T,$M" &
s $N "r-rel=$T,$F,Relief=100" "r-paintrel=$T,$M,Relief=100" "r-relcross=$T,$F,Relief=100,Grain=1" "r-relstrip=$T,$F,Relief=100,Lamp shape=1" &
s $N "r-relnear=$T,$F,Relief=100,Lamp distance=0" "r-relleft=$T,$F,Relief=100,Turn=-90" "r-relright=$T,$F,Relief=100,Turn=90" "r-close=10:08:05.0,$F,Relief=100" "r-close0=10:08:05.0,$F" &
wait
