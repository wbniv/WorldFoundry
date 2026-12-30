cd /src; export SKY_ENGINE=/build/wf-game/src/engine/wf_game SKY_LEVEL=/build/x/new.iff
B="Time of day=2,Camera drift=1,Rings=6,Wheels=6,Base and arms=6,Dial=6,Lighting=1"
for v in "paint=Time of day=2,Camera drift=1" "hyb0=$B" "hyb=$B,Reflections=100" "off=$B,Metal=2,Relief=100" "on=$B,Metal=2,Relief=100,Reflections=100"; do n=${v%%=*}; s=${v#*=}
 for m in "a=10:08:27" "b=10:08:05"; do
  ( for k in 0 1 2 3 4 5 6 7; do f=$(printf %03d $((k*333/10+100))); echo "s-$n-${m%%=*}-$k=${m#*=}.$f,$s"; done | { mapfile -t J; xvfb-run -a -s "-screen 0 1280x720x24 -noreset" python3 wflevels/triple_axis_tourbillon/capture_sky.py "${J[@]}" 2>&1 | grep -v '^shot' | tail -n 3; } ) &
 done; done; wait
