import subprocess,shutil
exec(open("anim.py").read().split("A=9.42")[0].replace('/anim"','/anim_c"'))
M="../assets/mascot_stop.mp4"
s=seq("stop",3.8,4.1,M); t=seq("tip",8.8,3.4)
fc=("[1:v]split=3[s1][s2][s3];[s1]scale=-1:760,setpts=PTS+1.5/TB[a1];[s2]scale=-1:760,setpts=PTS+8.15/TB[a2];[s3]scale=-1:700,setpts=PTS+14.35/TB[a3];[2:v]scale=-1:760,setpts=PTS+21.88/TB[a4];"
 "[0:v][a1]overlay=(W-w)/2:1120:eof_action=repeat:enable='between(t,1.5,3.95)'[v1];[v1][a2]overlay=(W-w)/2:1160:eof_action=repeat:enable='between(t,8.15,11.05)'[v2];"
 "[v2][a3]overlay=(W-w)/2:1230:eof_action=repeat:enable='between(t,14.35,17.65)'[v3];[v3][a4]overlay=(W-w)/2:1100:eof_action=repeat:enable='gte(t,21.88)*lt(t,23.5)',format=yuv420p[v];"
 "[3:a]atrim=0:26,volume=0.15,afade=t=in:d=0.3,aresample=48000[m];"
 "aevalsrc='0.22*(sin(2*PI*880*t)+sin(2*PI*1100*t))*lt(mod(t,0.2),0.12)':s=48000:d=0.45[r];"
 "[0:a][m][r]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.89:level=disabled[au]")
subprocess.run(["ffmpeg","-v","error","-y","-i","courier_final.mp4","-framerate","24","-i",s,"-framerate","24","-i",t,"-stream_loop","-1","-i",MUS,"-filter_complex",fc,"-map","[v]","-map","[au]","-c:v","libx264","-preset","veryfast","-crf","20","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart","courier_v1.mp4"],check=True); print("ok")
