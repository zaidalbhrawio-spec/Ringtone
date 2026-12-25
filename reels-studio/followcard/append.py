"""Append the follow card to a reel. usage: append.py in.mp4 card.mp4 out.mp4"""
import sys, subprocess, json
src, card, out = sys.argv[1:4]
pr = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', src]))
has_a = any(s['codec_type'] == 'audio' for s in pr['streams'])
v = '[0:v]scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,fps=30,setsar=1,format=yuv420p[v0];' \
    '[1:v]fps=30,setsar=1,format=yuv420p[v1];'
a0 = '[0:a]aformat=sample_rates=44100:channel_layouts=stereo[a0];' if has_a else \
     'anullsrc=r=44100:cl=stereo[s];[s][0:v]atrim=0:1[a0];'
if not has_a:
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src]))
    a0 = f'anullsrc=r=44100:cl=stereo,atrim=0:{d}[a0];'
f = v + a0 + '[1:a]aformat=sample_rates=44100:channel_layouts=stereo[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', card, '-filter_complex', f, '-map', '[v]', '-map', '[a]',
                '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
print('ok', out)
