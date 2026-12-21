cd /tmp/lk
run(){ k=$1; st=$2; rx=$3; ry=$4; spp=$5
  SHOTS=/tmp/s7/r/$k/plan.json STYLE=$st MODE=anim OUT=/tmp/s7/r/$k/frames RX=$rx RY=$ry SPP=$spp python3 /tmp/s7/scene7.py > /tmp/s7/r/$k/render.log 2>&1; echo "FIN $k" >> /tmp/s7/progress.log; }
run clay clay 540 960 10
run feature feature 540 960 10
