import subprocess,os,glob,shutil
from PIL import Image,ImageFilter,ImageChops
SRC="/root/.claude/projects/-root-myproject/memory/aam-aadmi-pipeline/assets/mascot_stop_thumbs.mp4"; MUS="/root/.claude/projects/-root-myproject/memory/aam-aadmi-pipeline/assets/music_suspense.mp3"
T="/tmp/claude-0/s/866035224993/scratchpad/anim"; shutil.rmtree(T,ignore_errors=True)
def seq(name,ss,dur,src=None):
    d=f"{T}/{name}"; os.makedirs(d)
    subprocess.run(["ffmpeg","-v","error","-ss",str(ss),"-t",str(dur),"-i",src or SRC,"-vf","fps=24",f"{d}/%04d.png"],check=True)
    for f in glob.glob(d+"/*.png"):
        im=Image.open(f).convert("RGB"); r,g,bl=im.split()
        gt=lambda c,v:c.point(lambda p:255 if p>v else 0).convert("1")
        lt=lambda c,v:c.point(lambda p:255 if p<v else 0).convert("1")
        AND=ImageChops.logical_and
        red=AND(AND(gt(r,170),lt(g,90)),lt(bl,90)).convert("L").crop((260,140,470,305))
        bb=red.getbbox(); n=sum(1 for p in red.getdata() if p)
        if bb and 15<n<700:
            cx=260+(bb[0]+bb[2])//2; cy=140+(bb[1]+bb[3])//2
            ring=[im.getpixel((x,y)) for x in range(cx-8,cx+8) for y in range(cy-22,cy-12)]
            ring=sorted([p for p in ring if p[0]>180 and p[1]>110])
            if ring:
                full=Image.new("L",im.size,0); full.paste(red,(260,140)); full=full.filter(ImageFilter.MaxFilter(7))
                im.paste(Image.new("RGB",im.size,ring[len(ring)//2]),(0,0),full)
        r,g,bl=im.split()
        key=AND(gt(ImageChops.subtract(bl,r),45),gt(ImageChops.subtract(bl,g),22)).convert("L")
        al=ImageChops.invert(key).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
        out=im.convert("RGBA"); out.putalpha(al)
        out.crop((170,100,550,1190)).save(f)
    return d+"/%04d.png"
A=9.42; B=19.64
s=seq("stop",1.3,6.6,SRC.replace("mascot_stop_thumbs","mascot_stop"))
h=seq("hook",4.6,1.2,SRC.replace("mascot_stop_thumbs","mascot_stop"))
t=seq("tip",8.6,7.2)
ff=["ffmpeg","-v","error","-y","-i","hospital_apk_final.mp4","-framerate","24","-i",s,"-framerate","24","-i",t,"-stream_loop","-1","-i",MUS,"-framerate","24","-i",h,"-filter_complex",
 f"[4:v]scale=-1:800,setpts=PTS+1.5/TB[h];[1:v]scale=-1:800,setpts=PTS*{4.4/6.6}+{A}/TB[s];[2:v]scale=-1:720,setpts=PTS+{B}/TB[t];"
 f"[0:v][h]overlay=(W-w)/2:1100:eof_action=pass:enable='between(t,1.5,2.6)'[z];"
 f"[z][s]overlay=(W-w)/2:1100:eof_action=pass:enable='between(t,{A},{A+4.4})'[a];"
 f"[a][t]overlay=(W-w)/2:1205:eof_action=pass:enable='between(t,{B},{B+7.2})',format=yuv420p[v];"
 f"[3:a]atrim=0:28,volume=0.15,afade=t=in:d=0.3,aresample=48000[m];"
 f"[0:a][m]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89:level=disabled,afade=t=out:st=27.4:d=0.6[au]",
 "-map","[v]","-map","[au]","-c:v","libx264","-preset","veryfast","-crf","20","-c:a","aac","-b:a","160k","-t","28.0","-movflags","+faststart","hospital_apk_v5.mp4"]
subprocess.run(ff,check=True); print("ok")
