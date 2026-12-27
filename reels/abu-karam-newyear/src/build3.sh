# build3.sh j|m|d
# stops if any worker fails, so old segments never get joined
cd /tmp/w/v; R=$1; rm -f /tmp/w/n/$R[0-3].mp4; N=$(python3 -c "import tl$R as t;print(int(t.END*30))"); Q=$(((N+3)/4))
for i in 0 1 2 3; do b=$(((i+1)*Q)); [ $b -gt $N ] && b=$N; python3 film$R.py r $((i*Q)) $b /tmp/w/n/$R$i.mp4 & P="$P $!"; done; python3 snd.py $R & P="$P $!"; for p in $P; do wait $p || { echo FAILED; exit 1; }; done
for i in 0 1 2 3; do echo "file /tmp/w/n/$R$i.mp4"; done > /tmp/w/n/$R.txt
ffmpeg -v error -y -f concat -safe 0 -i /tmp/w/n/$R.txt -i /tmp/w/a/mix_$R.wav -c:v copy -af loudnorm=I=-15:TP=-1.5 -ar 48000 -ac 2 -c:a aac -b:a 192k -movflags +faststart -shortest /tmp/w/n/$R.mp4
ffprobe -v error -show_entries format=duration,size:stream=width,height,nb_frames -of csv=p=0 /tmp/w/n/$R.mp4
