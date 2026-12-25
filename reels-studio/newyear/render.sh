#!/bin/bash
# full render: party beat at 24 fps, everything else at 12 fps (as in b10)
cd /tmp/lk/ny; export COUNT=$(cat count.json) SHOTS=$PWD/shots.json OUT=$PWD/frames MODE=anim RX=540 RY=960 SPP=6
S=/home/user/Ringtone/reels-studio/newyear/scene_ny.py
ONLY=NY_ZERO STEP=1 python3 $S && ONLY=NY_HOOK,NY_COUNT,NY_SHOUT,S5,S5b,NY_CALM STEP=2 python3 $S && echo ALLDONE
