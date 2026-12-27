cd /tmp/w/v; N=$(python3 -c "from tl2 import *;print(int(END*FPS))"); Q=$(((N+3)/4))
for i in 0 1 2 3; do b=$(((i+1)*Q)); [ $b -gt $N ] && b=$N; python3 film2.py r $((i*Q)) $b /tmp/w/p$i.mp4 & done; python3 audio2.py & wait
for i in 0 1 2 3; do echo "file /tmp/w/p$i.mp4"; done > /tmp/w/l.txt
ffmpeg -v error -y -f concat -safe 0 -i /tmp/w/l.txt -i /tmp/w/a/mix.wav -c:v copy -af loudnorm=I=-15:TP=-1.5 -ar 48000 -ac 2 -c:a aac -b:a 192k -movflags +faststart -shortest /tmp/w/amman_aqaba.mp4
ffprobe -v error -show_entries format=duration,size:stream=width,height,nb_frames -of csv=p=0 /tmp/w/amman_aqaba.mp4
