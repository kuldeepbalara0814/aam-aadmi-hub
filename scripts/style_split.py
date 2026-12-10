# job-fraud Short: full-frame PIL scenes (yellow/black/red), slow zoom, mascot + music pass.
import json,os,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
exec(open("anim.py").read().split("A=9.42")[0].replace('/anim"','/anim_j"'))
Y=(255,214,10);K=(11,11,11);R=(208,0,0);W=(255,255,255)
D="jobfraud"; OUT=D+"/scenes"; os.makedirs(OUT,exist_ok=True)
F=lambda z:ImageFont.truetype("../fonts/Mukta-ExtraBold.ttf",z,layout_engine=ImageFont.Layout.RAQM)
SHOT=json.load(open(D+"/shots.json")) if os.path.exists(D+"/shots.json") else {}
def new(bg): im=Image.new("RGB",(1080,1920),bg); return im,ImageDraw.Draw(im)
def T(d,y,s,z,col,x=480,**k):
    while d.textlength(s,font=F(z))>820: z-=4
    d.text((x,y),s,font=F(z),fill=col,anchor="mm",**k)
def pill(d,y,s,bg,fg,z=64):
    w=d.textlength(s,font=F(z))+80; d.rounded_rectangle((480-w/2,y-60,480+w/2,y+60),60,fill=bg); T(d,y,s,z,fg)
def shot(im,d,key,box,label):
    x0,y0,x1,y1=box
    d.rounded_rectangle((x0-10,y0-10,x1+10,y1+10),24,fill=W,outline=R,width=8)
    if key in SHOT:
        p,crop=SHOT[key]; s=Image.open(p).convert("RGB").crop(tuple(crop)); k=min((x1-x0)/s.width,(y1-y0)/s.height)
        s=s.resize((int(s.width*k),int(s.height*k)),Image.LANCZOS); im.paste(s,((x0+x1-s.width)//2,(y0+y1-s.height)//2))
    else: T(d,(y0+y1)//2,"SCREENSHOT "+key,60,(150,150,150))
    d.text((480,y1+50),label,font=F(34),fill=(130,130,130),anchor="mm")
def mascot(im,x,y,h):
    m=Image.open("mascot/mascot_cutout.png").convert("RGBA"); m=m.crop(m.getbbox()); m=m.resize((int(m.width*h/m.height),h),Image.LANCZOS); im.paste(m,(x,y),m)
S=[]
# 0 hook = cover: full-screen AI image, big words in the dark top area
im=Image.open("/sdcard/Download/798540623_1796907426784543.png").convert("RGB").resize((1080,1935),Image.LANCZOS).crop((0,0,1080,1920)); d=ImageDraw.Draw(im)
d.rectangle((0,150,1080,250),fill=R); T(d,200,"ठगी अलर्ट",70,W)
T(d,390,"₹2 लाख",260,Y,stroke_width=10,stroke_fill=K); T(d,590,"देने से पहले रुको!",110,W,stroke_width=8,stroke_fill=K)
d.text((40,1420),"AI से बनी काल्पनिक तस्वीर",font=F(34),fill=(225,225,225),anchor="lm",stroke_width=3,stroke_fill=K); S.append(im)
# 1 fee cap
im,d=new(R); pill(d,330,"रजिस्टर्ड एजेंट",W,R); T(d,520,"ज़्यादा से ज़्यादा",90,W)
d.rectangle((0,660,1080,1090),fill=Y); T(d,830,"₹30,000",260,K); T(d,1010,"+ 18% GST",110,R)
T(d,1230,"इससे ऊपर नहीं",100,W); S.append(im)
# 2 receipt
im,d=new(K); T(d,330,"और",90,W); T(d,490,"रसीद ज़रूरी",160,Y)
d.polygon([(230,640),(730,640),(730,1420)]+[(730-i*50,1420+(40 if i%2 else 0)) for i in range(1,10)]+[(230,1420)],fill=W)
T(d,730,"रसीद",90,K)
for i,(a,b) in enumerate((("एजेंट","✓"),("लाइसेंस नं.",""),("रकम","₹"),("तारीख",""),("साइन",""))):
    y=860+i*100; d.text((280,y),a,font=F(54),fill=K,anchor="lm"); d.line((520,y+20,690,y+20),fill=(160,160,160),width=4)
S.append(im)
# 3 emigrate check
im,d=new(Y); pill(d,300,"पैसे से पहले",K,Y); T(d,470,"एजेंट का नाम",130,K); T(d,630,"यहाँ जाँचो",150,R)
shot(im,d,"1",(60,740,920,1370),"तस्वीर: emigrate.gov.in"); S.append(im)
# 4 not listed
im,d=new(K); T(d,320,"नाम नहीं मिला?",130,W); d.rectangle((0,430,1080,700),fill=R); T(d,560,"₹0 दो!",200,W)
p=Image.open(SHOT["2"][0]).convert("RGB")
T(d,830,"सरकारी पोर्टल पर चेतावनी:",60,Y)
d.rounded_rectangle((50,900,910,1250),24,fill=W,outline=R,width=10)
for box,y in (((204,1690,427,1724),990),((427,1690,704,1724),1150)):
    c=p.crop(box); k=min(820/c.width,150/c.height); c=c.resize((int(c.width*k),int(c.height*k)),Image.LANCZOS); im.paste(c,(480-c.width//2,y-c.height//2))
T(d,1340,"बिना रजिस्ट्रेशन = खतरा",80,W); d.text((480,1430),"तस्वीर: emigrate.gov.in",font=F(34),fill=(150,150,150),anchor="mm"); S.append(im)
# 5 visa
im,d=new((245,245,240))
d.rounded_rectangle((80,300,880,780),40,fill=R); T(d,450,"टूरिस्ट वीज़ा",130,W); T(d,640,"पर काम? नहीं!",100,Y)
d.line((100,320,860,760),fill=W,width=14)
d.rounded_rectangle((80,860,880,1340),40,fill=(20,120,60)); T(d,1010,"वर्क वीज़ा",150,W); T(d,1200,"ही चाहिए",110,Y); S.append(im)
# 6 contract
im,d=new(Y); T(d,330,"कॉन्ट्रैक्ट पर",130,K); T(d,500,"3 साइन देखो",150,R)
for i,n in enumerate(("1  मालिक","2  एजेंट","3  आप")):
    y=720+i*230; d.rounded_rectangle((90,y-90,870,y+90),30,fill=K); d.text((150,y),n,font=F(100),fill=W,anchor="lm")
    d.line((540,y,585,y+45,680,y-50),fill=Y,width=20,joint="curve")
S.append(im)
# 7 helpline
im,d=new(R); T(d,300,"शक हो तो",110,W); d.rectangle((0,410,1080,720),fill=W); T(d,565,"1800 11 3090",160,R)
T(d,800,"मुफ़्त कॉल करो",110,Y)
shot(im,d,"3",(60,900,920,1390),"तस्वीर: emigrate.gov.in (PBSK)"); pill(d,1530,"विदेश जाने वाले दोस्त को भेजो",Y,K,56); S.append(im)
durs=json.load(open(D+"/durs.json"))[:8]; GAP=0.35; TAIL=0.5
lens=[round(x+GAP,3) for x in durs]; lens[-1]+=TAIL-GAP; total=round(sum(lens),3)
starts=[round(sum(lens[:i]),3) for i in range(8)]
def run(*a): subprocess.run(["ffmpeg","-v","error","-y",*a],check=True)
for i,(im,L) in enumerate(zip(S,lens)):
    im.save(f"{OUT}/{i}.png"); n=round(L*30)
    z=f"1.0+0.04*on/{n}+0.09*gte(on,48)"
    if i: z=f"max(1.0,1.12-on*0.012)+0.025*on/{n}"+(f"+0.09*gte(on,{n//2})" if L>2.4 else "")
    run("-i",f"{OUT}/{i}.png","-vf",f"scale=2160:3840,zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s=1080x1920:fps=30,format=yuv420p","-frames:v",str(n),"-c:v","libx264","-preset","veryfast","-crf","18",f"{OUT}/{i}.mp4")
    run("-i",f"{D}/t{i}.wav","-af",f"aresample=48000,apad,atrim=0:{n/30}","-ac","1",f"{OUT}/{i}.wav")
for e in ("mp4","wav"): open(f"{OUT}/{e}.txt","w").write("".join(f"file '{i}.{e}'\n" for i in range(8)))
run("-f","concat","-safe","0","-i",f"{OUT}/mp4.txt","-c","copy",f"{D}/base.mp4")
run("-f","concat","-safe","0","-i",f"{OUT}/wav.txt","-c","copy",f"{D}/voice.wav")
starts=[sum(round(l*30) for l in lens[:i])/30 for i in range(8)]; total=sum(round(l*30) for l in lens)/30
M="../assets/mascot_stop.mp4"
s=seq("stop",3.8,4.1,M); t=seq("tip",8.8,3.4)
a,b=starts[2],starts[3]; c,e=starts[5],starts[6]
fc=(f"color=0xFFFFFF:s=1080x14:r=30[bar];[0:v][bar]overlay=x='-1080+1080*t/{total}':y=0:shortest=1[p];"
 f"[1:v]scale=-1:460,setpts=PTS+{starts[4]}/TB[a1];[2:v]scale=-1:340,setpts=PTS+{starts[7]}/TB[a2];"
 f"[p][a1]overlay=(W-w)/2:1465:eof_action=repeat:enable='between(t,{starts[4]},{starts[5]-0.03})'[v1];"
 f"[v1][a2]overlay=40:1560:eof_action=repeat:enable='gte(t,{starts[7]})',format=yuv420p[v0];[v0][5:v]overlay=480-w/2:1230-h/2:enable='between(t,1.0,1.12)'[v1s];[v1s][6:v]overlay=480-w/2:1230-h/2:enable='between(t,1.12,{starts[1]-0.03})'[v];"
 f"[4:a]atrim=0:{total},volume=0.15,aresample=48000[m];"
 f"aevalsrc='0.16*sin(2*PI*(850*t-30*cos(2*PI*3*t)))':s=48000:d=0.9[r];"
 +"".join(f"anoisesrc=d=0.18:a=0.25:r=48000,highpass=f=900,afade=t=in:d=0.09,afade=t=out:st=0.09:d=0.09,adelay={int(x*1000)-90}[w{i}];" for i,x in enumerate(starts) if i)
 +"aevalsrc='0.5*sin(2*PI*55*t)*exp(-7*t)':s=48000:d=0.6[boom];aevalsrc='0.9*sin(2*PI*75*t)*exp(-14*t)':s=48000:d=0.35,adelay=1000[th];[3:a][m][r][boom][th]"+"".join(f"[w{i}]" for i in range(1,8))+"amix=inputs=12:normalize=0:duration=first,alimiter=limit=0.89:level=disabled[au]")
run("-i",f"{D}/base.mp4","-framerate","24","-i",s,"-framerate","24","-i",t,"-i",f"{D}/voice.wav","-stream_loop","-1","-i",MUS,"-i",D+"/st2.png","-i",D+"/st1.png","-filter_complex",fc,"-map","[v]","-map","[au]","-c:v","libx264","-preset","veryfast","-crf","20","-c:a","aac","-b:a","160k","-t",str(total),"-movflags","+faststart",f"{D}_v1.mp4")
Image.open(f"{OUT}/0.png").save(f"{D}/thumb.jpg",quality=95)
print("total",total,[round(x,2) for x in starts])
