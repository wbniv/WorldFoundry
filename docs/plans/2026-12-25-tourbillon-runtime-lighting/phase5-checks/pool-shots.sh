cd /src; export SKY_ENGINE=/build/wf-game/src/engine/wf_game
M="Time of day=2,Camera drift=1,Rings=6,Wheels=6,Base and arms=6,Dial=6,Lighting=1"; F="$M,Metal=2"
s(){ lvl=$1; shift; SKY_LEVEL=$lvl xvfb-run -a -s "-screen 0 1280x720x24 -noreset" python3 wflevels/triple_axis_tourbillon/capture_sky.py "$@" 2>&1 | tail -n 3; }
N=/src/wflevels/triple_axis_tourbillon-standalone.iff; O=/build/x/ship.iff; T=10:08:27.0
P="$M,Metal=2,Relief=100"
s $N "r-new-def=$T,Time of day=2,Camera drift=1" "r-new-night=$T,Time of day=4,Camera drift=1" "p-rel=$T,$P" "p-pool=$T,$P,Reflections=100" &
s $N "p-paint=$T,$M" "p-paintpool=$T,$M,Reflections=100" "p-half=$T,$P,Reflections=50" "p-left=$T,$P,Reflections=100,Turn=-60" &
s $N "p-strip=$T,$P,Reflections=100,Lamp shape=1" "p-scene=$T,Time of day=2,Camera drift=1,Rings=6,Wheels=6,Base and arms=6,Dial=6,Lighting=4,Relief=100,Reflections=100,Metal=2" "p-scene0=$T,Time of day=2,Camera drift=1,Rings=6,Wheels=6,Base and arms=6,Dial=6,Lighting=4,Relief=100,Metal=2" &
wait
