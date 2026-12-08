#!/usr/bin/env python3
"""Data-driven Short builder. python3 kit.py VIDEO.json [voice|build|frames t1 t2..]
VIDEO.json = {id,theme,pace,disclaimer,scenes:[{type,say:[..],...}]}
Voice: Sarvam Bulbul v4 flash, speaker amit_hi_conversational (locked). Never prints key."""
import re,subprocess,json,os,sys,math,unicodedata
HERE=os.path.dirname(os.path.abspath(__file__))
FONTS="/root/.claude/projects/-root-myproject/memory/aam-aadmi-pipeline/fonts"
SAFE="/root/.claude/projects/-root-myproject/memory/aam-aadmi-short-scripts/safe.sh"
TRIM="silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=stop_periods=-1:stop_duration=0.18:stop_silence=0.08:stop_threshold=-45dB,atempo=1.02,aresample=48000"
TTS="/root/.claude/projects/-root-myproject/memory/aam-aadmi-short-scripts/tts.py"
CTA="ऐसे ही काम की जानकारी के लिए, आम आदमी के काम को सब्सक्राइब कर लें।"
def c(h): return "&H"+h[4:]+h[2:4]+h[:2]+"&"
def ts(t):
    x=round(t*100); return f"{x//360000}:{x//6000%60:02}:{x//100%60:02}.{x%100:02}"
def rr(w,h,r=30):
    r=max(1,min(r,w//2,h//2))
    return (f"m {r} 0 l {w-r} 0 b {w} 0 {w} 0 {w} {r} l {w} {h-r} b {w} {h} {w} {h} {w-r} {h} l {r} {h} b 0 {h} 0 {h} 0 {h-r} l 0 {r} b 0 0 0 0 {r} 0")
def circ(r):
    k=int(r*0.552)
    return (f"m {r} 0 b {r+k} 0 {2*r} {r-k} {2*r} {r} b {2*r} {r+k} {r+k} {2*r} {r} {2*r} b {r-k} {2*r} 0 {r+k} 0 {r} b 0 {r-k} {r-k} 0 {r} 0")
def rect(w,h): return f"m 0 0 l {w} 0 l {w} {h} l 0 {h}"
def poly(pts): return "m "+" l ".join(f"{int(x)} {int(y)}" for x,y in pts)
KK=0.9; CX=520; DY=-30
KS=1.35
def tw(t,size):
    size=size*KS; w=0
    for ch in t:
        if unicodedata.category(ch) in("Mn","Mc","Cf"): continue
        w+= 0.64 if ch.isascii() and ch!=" " else (0.30 if ch==" " else 0.50)
    return w*size
def wrap(t,size,maxw):
    out=[];cur=""
    for wd in t.split(" "):
        n=(cur+" "+wd).strip()
        if tw(n,size)>maxw and cur: out.append(cur); cur=wd
        else: cur=n
    if cur: out.append(cur)
    return out
# ---------------- themes (palette + font + decoration + card style) -------------
TH={
 "slate":  dict(font="Mukta ExtraBold",bg="0F172A",ink="FFFFFF",sub="CBD5E1",acc="D90429",acc2="FFD60A",card="1E293B",cardink="FFFFFF",deco="none",cs="glow",sbg="FFFFFF",dis="94A3B8"),
 "neon":   dict(font="Mukta ExtraBold",bg="0E1033",ink="FFFFFF",sub="B9C0FF",acc="2EF2D0",acc2="FF4FA3",card="1C2060",cardink="FFFFFF",deco="grid",cs="glow",sbg="FFFFFF",dis="9AA3FF"),
 "sunrise":dict(font="Hind",bg="FFF1DC",ink="3B1F0E",sub="7A4A2A",acc="F26B1D",acc2="1B7F5C",card="FFFFFF",cardink="3B1F0E",deco="sun",cs="sticker",sbg="3B1F0E",dis="7A4A2A"),
 "news":   dict(font="Rozha One",bg="F4F1EA",ink="111111",sub="444444",acc="C1121F",acc2="111111",card="FFFFFF",cardink="111111",deco="news",cs="sharp",sbg="111111",dis="555555"),
 "forest": dict(font="Noto Serif Devanagari",bg="0F3D2E",ink="FFF7E0",sub="CFE8D5",acc="F5C542",acc2="7FE0A5",card="1B5A44",cardink="FFF7E0",deco="leaf",cs="round",sbg="F5C542",dis="CFE8D5"),
 "blue":   dict(font="Noto Sans Devanagari",bg="1648B8",ink="FFFFFF",sub="CFE0FF",acc="FFD23F",acc2="FFFFFF",card="1E5BDB",cardink="FFFFFF",deco="blueprint",cs="outline",sbg="FFD23F",dis="CFE0FF"),
 "pop":    dict(font="Kalam",bg="F3E8FF",ink="2A1250",sub="5B3C8C",acc="E0457B",acc2="1FA79A",card="FFFFFF",cardink="2A1250",deco="dots",cs="sticker",sbg="2A1250",dis="5B3C8C"),
 "split":  dict(font="Mukta",bg="FFD60A",ink="0B0B0B",sub="2B2B2B",acc="D00000",acc2="0B0B0B",card="0B0B0B",cardink="FFFFFF",deco="split",cs="sharp",sbg="0B0B0B",dis="DDDDDD"),
}
class Kit:
    def __init__(s,V):
        s.V=V; s.id=V["id"]; s.th=TH[V["theme"]]; s.dir=f"{HERE}/{s.id}"; os.makedirs(s.dir,exist_ok=True)
        s.sc=V["scenes"]+[{"type":"end","say":[],"dur":1.0}]
        s.EV=[]; s.gap=0.3; s.tail=0.3
        dj=f"{s.dir}/durs.json"; s.d=json.load(open(dj)) if os.path.exists(dj) else [3.0]*len(s.sc)
        s.t=[];x=0
        for v in s.d: s.t.append(round(x,2)); x+=v+s.gap
        s.DUR=round(x-s.gap+s.tail,2); s.t.append(s.DUR)
    # ---- low level
    def add(s,a,b,l,txt,raw=False):
        if l>=2 and not raw:
            def P(m): return "\\pos(%d,%d)"%(round(CX+(float(m.group(1))-540)*KK),round(960+(float(m.group(2))-960)*KK+DY))
            txt=re.sub(r"\\pos\((-?[\d.]+),(-?[\d.]+)\)",P,txt)
            txt=re.sub(r"\\fs(\d+)",lambda m:"\\fs%d"%round(int(m.group(1))*KK),txt)
            if "\\p1" in txt: txt=txt.replace("\\p1","\\fscx%d\\fscy%d\\p1"%(KK*100,KK*100),1)
        s.EV.append(f"Dialogue: {l},{ts(a)},{ts(b)},D,,0,0,0,,{txt}")
    def shp(s,a,b,x,y,path,col,l=2,extra="",outl=None):
        o=f"\\bord4\\3c{c(outl)}" if outl else "\\bord0"
        s.add(a,b,l,f"{{\\an7\\pos({x},{y}){o}\\shad0\\1c{c(col)}{extra}\\p1}}{path}")
    def T(s,a,b,x,y,size,col,text,pop=True,l=6,an=5,bord=0,bc="000000"):
        size=int(size*KS)
        t=re.sub(r"[A-Za-z0-9₹][A-Za-z0-9.,\-₹/:%+]*(?: [A-Za-z0-9₹][A-Za-z0-9.,\-₹/:%+]*)*",lambda m:"{\\fs%d}%s{\\fs%d}"%(int(size*0.8),m.group(),size),text)
        an_="\\fscx70\\fscy70\\alpha&HFF&\\t(0,200,\\fscx100\\fscy100\\alpha&H00&)" if pop and a>0.05 else "\\fscx85\\fscy85\\t(0,260,\\fscx100\\fscy100)" if pop else ""
        s.add(a,b,l,f"{{\\an{an}\\pos({x},{y})\\fs{size}\\1c{c(col)}\\3c{c(bc)}\\bord{bord}\\shad0{an_}}}{t}")
    def fin(s,dt): return f"\\alpha&HFF&\\t({int(dt*1000)},{int(dt*1000)+180},\\alpha&H00&)"
    def para(s,a,b,y0,text,size,col,dt=0,step=None,maxw=900,x=540,an=5,pop=True,l=6):
        ls=[]; step=int(step*KS) if step else None
        for part in text.split("|"): ls+=wrap(part,size,maxw)
        step=step or int(size*KS*1.3)
        for i,ln in enumerate(ls):
            sz=size
            while tw(ln,sz)>maxw+40 and sz>30: sz-=2
            s.T(a+dt,b,x,y0+i*step,sz,col,ln,pop,l,an)
        return y0+len(ls)*step
    # ---- cards by style
    def card(s,a,b,x,y,w,h,fill=None,dt=0,col2=None):
        th=s.th; fill=fill or th["card"]; f=s.fin(dt) if dt else ""; cs=th["cs"]
        if cs=="round": s.shp(a,b,x,y,rr(w,h,36),fill,3,f)
        elif cs=="sharp": s.shp(a,b,x,y,rect(w,h),fill,3,f)
        elif cs=="sticker":
            s.shp(a,b,x+12,y+14,rect(w,h),th["ink"],3,f); s.shp(a,b,x,y,rect(w,h),fill,4,f,outl=th["ink"])
        elif cs=="glow":
            s.shp(a,b,x-6,y-6,rr(w+12,h+12,40),th["acc"],3,f+"\\blur8"); s.shp(a,b,x,y,rr(w,h,36),fill,4,f)
        else: s.shp(a,b,x,y,rr(w,h,28),fill,3,f,outl=th["acc"])
    def pill(s,a,b,cx,cy,text,col,tcol="FFFFFF",size=46,dt=0):
        w=int(tw(text,size))+90; f=s.fin(dt) if dt else ""
        s.shp(a,b,cx-w//2,cy-48,rr(w,96,48),col,5,f); s.T(a+dt,b,cx,cy,size,tcol,text,bool(dt),7)
    def bg(s,a,b):
        th=s.th; d=th["deco"]; s.shp(a,b,0,0,rect(1080,1920),th["bg"],0)
        if d=="grid":
            for i in range(0,1920,90): s.shp(a,b,0,i,rect(1080,2),"1E2470",1)
            for i in range(0,1080,90): s.shp(a,b,i,0,rect(2,1920),"1E2470",1)
        elif d=="sun":
            s.shp(a,b,640,-260,circ(420),"FFD9A0",1); s.shp(a,b,-200,1500,circ(330),"FFE3B8",1)
        elif d=="news":
            for i in range(0,1920,60): s.shp(a,b,60,i,rect(2,0),"F4F1EA",1)
        elif d=="leaf":
            s.shp(a,b,-120,-120,circ(300),"15523E",1); s.shp(a,b,780,1560,circ(380),"15523E",1)
        elif d=="blueprint":
            for i in range(0,1920,60): s.shp(a,b,0,i,rect(1080,1),"3B6DE0",1)
            for i in range(0,1080,60): s.shp(a,b,i,0,rect(1,1920),"3B6DE0",1)
        elif d=="dots":
            for yy in range(60,1900,140):
                for xx in range(60 if (yy//140)%2 else 130,1080,140): s.shp(a,b,xx,yy,circ(7),"E3CFF7",1)
        elif d=="split":
            s.shp(a,b,0,1640,rect(1080,280),"0B0B0B",1); s.shp(a,b,0,1630,rect(1080,10),th["acc"],1)
        hd=th["ink"] if d in("grid","leaf","blueprint") else th["sub"]
        s.T(a,b,540,120,38,hd,"आम आदमी के काम",False,7)
    # ---- visuals
    def visual(s,a,b,kind,arg,cx,cy):
        th=s.th; R=th["acc"]
        if kind=="alert":
            s.shp(a,b,cx-170,cy-150,poly([(170,0),(340,300),(0,300)]),R,3); s.T(a,b,cx,cy+80,125,"FFFFFF","!",False,6)
        elif kind=="sms":
            s.card(a,b,cx-400,cy-170,800,340,"FFFFFF"); s.shp(a,b,cx-400,cy-170,rect(800,70),th["acc2"] if th["acc2"]!="FFFFFF" else "333333",5)
            s.T(a,b,cx-360,cy-135,34,"FFFFFF","बैंक अलर्ट",False,7,4)
            s.T(a,b,cx,cy-10,70,"B00020",arg[0],True,7); s.T(a,b,cx,cy+90,40,"333333",arg[1],True,7)
        elif kind=="clock":
            s.shp(a,b,cx-190,cy-190,circ(190),R,3); s.shp(a,b,cx-160,cy-160,circ(160),"FFFFFF",4)
            s.shp(a,b,cx-8,cy-130,rect(16,130),"111111",5); s.shp(a,b,cx,cy-8,poly([(0,0),(90,60),(80,80),(-10,20)]),R,5)
            s.shp(a,b,cx-14,cy-14,circ(14),"111111",6); s.T(a,b,cx,cy+270,76,R,arg,True,7)
        elif kind=="money":
            s.shp(a,b,cx-190,cy-190,circ(190),R,3); s.T(a,b,cx,cy-10,170,"FFFFFF","₹",False,6); s.T(a,b,cx,cy+270,80,th["ink"],arg,True,7)
        elif kind=="shield":
            s.shp(a,b,cx-150,cy-190,poly([(150,0),(300,50),(300,190),(150,380),(0,190),(0,50)]),R,3)
            s.shp(a,b,cx-70,cy-30,poly([(0,50),(25,25),(70,70),(150,-40),(175,-15),(70,120)]),"FFFFFF",4)
        elif kind=="phone":
            s.shp(a,b,cx-130,cy-230,rr(260,460,44),th["ink"],3); s.shp(a,b,cx-110,cy-190,rr(220,380,20),R,4)
            s.T(a,b,cx,cy,90,"FFFFFF",arg or "AI",False,6)
        elif kind=="cross":
            s.shp(a,b,cx-170,cy-170,circ(170),"E5192E",3); s.shp(a,b,cx-110,cy-110,poly([(0,30),(30,0),(110,80),(190,0),(220,30),(140,110),(220,190),(190,220),(110,140),(30,220),(0,190),(80,110)]),"FFFFFF",4)
        elif kind=="tick":
            s.shp(a,b,cx-170,cy-170,circ(170),th["acc2"] if th["acc2"] not in("FFFFFF","0B0B0B","111111") else "1F8A4C",3)
            s.shp(a,b,cx-100,cy-60,poly([(0,80),(40,40),(90,90),(200,-40),(240,0),(90,170)]),"FFFFFF",4)
    # ---- scene renderers
    def scene(s,i):
        sc=s.sc[i]; a,b=s.t[i],s.t[i+1]-s.gap; ty=sc["type"]; th=s.th; d=s.d[i]; b=a+d+s.gap*0.9
        if sc.get("pic"):
            p,px,py,ph=sc["pic"]; s.OV.append((p,px,f"'{py}+140*max(0\\,1-(t-{a+0.4:.2f})/0.3)'",ph,a+0.4,b))
        if sc.get("mascot"):
            mx,my,mh=sc["mascot"]; s.OV.append((f"{HERE}/mascot/mascot_cover.png",mx,f"'{my}+160*max(0\\,1-(t-{a:.2f})/0.35)+8*sin(5*t)'",mh,a,b))
        s.bg(a,(s.t[i+1]+0.04) if i+1<len(s.sc) else s.DUR)
        if ty=="hook":
            if sc.get("chip"): s.pill(a,b,540,330,sc["chip"],th["acc"],"FFFFFF" if th["acc"] not in("FFD23F","F5C542") else "111111")
            y=s.para(a,b,500,sc["l1"],96,th["ink"],0,110,940,pop=False)
            y=s.para(a,b,y+10,sc["l2"],96,th["acc"],0.25,110,940) if sc.get("l2") else y
            if sc.get("sub"): s.para(a,b,y+50,sc["sub"],64,th["sub"],0.5,74,880)
            v=sc.get("visual")
            if v: s.visual(a+0.1,b,v[0],v[1:] if len(v)>2 else (v[1] if len(v)>1 else None),540,1330)
            if v and len(v)>2 : pass
        elif ty=="step":
            s.shp(a,b,80,430,circ(80),th["acc"],4); s.T(a,b,160,518,100,"FFFFFF" if th["acc"] not in("FFD23F","F5C542") else "111111",str(sc["n"]),False,7)
            y=s.para(a,b,520,sc["title"],88,th["ink"],0,96,760,x=270,an=4,pop=False)
            ln=sc.get("lines",[]); h=50+len(ln)*135
            y0=max(y+60,780)
            s.card(a,b,70,y0,940,h,None,0.35)
            for k,t in enumerate(ln):
                s.T(a+0.7+k*0.6,b,540,y0+85+k*135,70,th["cardink"],t,True,7)
            if sc.get("chip"): s.pill(a,b,540,y0+h+100,sc["chip"],th["acc"],"FFFFFF" if th["acc"] not in("FFD23F","F5C542") else "111111",48,0.9)
            if sc.get("visual"): s.visual(a+0.3,b,sc["visual"][0],sc["visual"][1] if len(sc["visual"])>1 else None,540,y0+h+(380 if not sc.get("chip") else 420))
        elif ty=="fact":
            y=s.para(a,b,470,sc.get("top",""),66,th["sub"],0,80,900,pop=False) if sc.get("top") else 470
            s.T(a,b,540,max(y+190,720),sc.get("size",230),th["acc"],sc["big"],True,7)
            y=max(y+190,720)+170
            y=s.para(a,b,y,sc["label"],76,th["ink"],0.4,92,900)
            if sc.get("lines"):
                s.card(a,b,70,y+50,940,50+len(sc["lines"])*135,None,0.9)
                for k,t in enumerate(sc["lines"]): s.T(a+1.2+k*0.6,b,540,y+135+k*135,68,th["cardink"],t,True,7)
            if sc.get("visual"): s.visual(a+0.3,b,sc["visual"][0],sc["visual"][1] if len(sc["visual"])>1 else None,540,1480)
        elif ty=="warn":
            s.shp(a,b,80,300,rect(920,14),th["acc"],3)
            s.visual(a,b,"alert",None,540,540) if not sc.get("visual") else s.visual(a,b,sc["visual"][0],sc["visual"][1] if len(sc["visual"])>1 else None,540,540)
            y=s.para(a,b,900,sc["title"],96,th["acc"],0.2,110,900)
            ln=sc.get("lines",[])
            for k,t in enumerate(ln): y=s.para(a,b,y+40,t,64,th["ink"],0.9+k*0.6,76,880)
        elif ty=="shot":
            y=s.para(a,b,360,sc["title"],92,th["ink"],0,112,940,pop=False)
            if sc.get("chip"): s.pill(a,b,540,690,sc["chip"],th["acc"],"FFFFFF" if th["acc"] not in("FFD23F","F5C542") else "111111",56,0.4)
            n=len(sc["imgs"]); H=sc.get("h",900) if n==1 else 860
            from PIL import Image as _I
            _p=sc["imgs"][0]; _im=_I.open(_p if os.path.isabs(_p) else f"{HERE}/{_p}"); W=int(H*_im.width/_im.height)
            xs=[540-W//2] if n==1 else [540-W-20,540+20]
            for k,im in enumerate(sc["imgs"]): s.OV.append((im,round(CX+(xs[k]-540)*KK),round(960+(770-960)*KK+DY),round(H*KK),a+0.0+k*0.3,b))
            s.T(a,b,540,1700,28,th["sub"],sc.get("credit","तस्वीर: Google Play पर सरकारी ऐप की listing"),False,8)
        elif ty=="end":
            s.shp(a,b,170,800,rr(740,200,50),th["acc"],3); s.T(a,b,540,900,84,"FFFFFF" if th["acc"] not in("FFD23F","F5C542") else "111111","आम आदमी के काम",False,7)
            s.T(a+0.2,b,540,1090,84,th["ink"],"सेव करें  •  शेयर करें",True,7)
        elif ty=="cta":
            s.T(a,b,540,640,56,th["ink"],"ऐसे ही काम की जानकारी के लिए",False)
            s.shp(a,b,150,720,rr(780,150,40),th["acc"],3); s.T(a,b,540,795,76,"FFFFFF" if th["acc"] not in("FFD23F","F5C542") else "111111","आम आदमी के काम",False,7)
            s.shp(a+0.5,b,300,950,rr(480,130,65),"D7263D",4,s.fin(0.5)); s.T(a+0.5,b,540,1015,56,"FFFFFF","Subscribe",True,7)
        elif ty=="q":
            s.para(a,b,600,s.V["question_show"],84,th["ink"],0,104,880,pop=False)
            s.shp(a+0.5,b,150,1000,rr(380,170,40),"1F8A4C",4,s.fin(0.5)); s.T(a+0.5,b,340,1085,84,"FFFFFF","हाँ",True,7)
            s.shp(a+0.8,b,550,1000,rr(380,170,40),"D7263D",4,s.fin(0.8)); s.T(a+0.8,b,740,1085,84,"FFFFFF","ना",True,7)
            s.T(a+1.2,b,540,1300,54,th["sub"],"Comment में बताओ ↓",True,7)
    # ---- pipeline
    def voice(s):
        env=dict(os.environ,HOME="/data/data/com.termux/files/home"); durs=[]; chars=0
        for i,sc in enumerate(s.sc):
            if not sc["say"]:
                subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i","anullsrc=r=48000:cl=mono","-t",str(sc.get("dur",1.4)),f"{s.dir}/t{i}.wav"],check=True); durs.append(sc.get("dur",1.4)); continue
            txt=" ".join(sc["say"]); chars+=len(txt)
            open(f"{s.dir}/{i}.txt","w",encoding="utf-8").write(txt)
            r=subprocess.run(["python3",TTS,f"{s.dir}/{i}.txt",f"{s.dir}/{i}.wav",str(s.V.get("pace",1.05))],env=env,capture_output=True,text=True)
            if r.returncode: print("TTS fail",i,r.stdout,r.stderr); sys.exit(1)
            subprocess.run(["ffmpeg","-v","error","-y","-i",f"{s.dir}/{i}.wav","-af",TRIM,"-ac","1",f"{s.dir}/t{i}.wav"],check=True)
            durs.append(round(float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{s.dir}/t{i}.wav"],capture_output=True,text=True).stdout),3))
        json.dump(durs,open(f"{s.dir}/durs.json","w")); open(f"{s.dir}/chars.txt","w").write(str(chars))
        print(s.id,"durs",durs,"total",round(sum(durs)+s.gap*(len(durs)-1)+s.tail,1),"chars",chars)
    def retrim(s):
        durs=[]
        for i,sc in enumerate(s.sc):
            if not sc["say"]:
                subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i","anullsrc=r=48000:cl=mono","-t",str(sc.get("dur",1.4)),f"{s.dir}/t{i}.wav"],check=True); durs.append(sc.get("dur",1.4)); continue
            subprocess.run(["ffmpeg","-v","error","-y","-i",f"{s.dir}/{i}.wav","-af",TRIM,"-ac","1",f"{s.dir}/t{i}.wav"],check=True)
            durs.append(round(float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{s.dir}/t{i}.wav"],capture_output=True,text=True).stdout),3))
        json.dump(durs,open(f"{s.dir}/durs.json","w")); print(s.id,"retrim",durs)
    def cover_split(s,cv):
        E=1.5; fade="\\fad(0,250)"; L=cv.get("lcol","E5192E"); Rr=cv.get("rcol","FFD23F"); dk=cv.get("dk","111111")
        s.add(0,E,20,f"{{\\an7\\pos(0,0)\\bord0\\shad0\\1c{c(L)}\\p1{fade}}}{rect(470,1920)}",True)
        s.add(0,E,20,f"{{\\an7\\pos(470,0)\\bord0\\shad0\\1c{c(Rr)}\\p1{fade}}}{rect(610,1920)}",True)
        s.add(0,E,21,f"{{\\an7\\pos(462,0)\\bord0\\shad0\\1c&HFFFFFF&\\p1{fade}}}{rect(16,1920)}",True)
        w=int(tw(cv["series"],54))+110
        s.add(0,E,21,f"{{\\an7\\pos(60,300)\\bord0\\shad0\\1c{c(dk)}\\p1{fade}}}{rr(w,100,50)}",True)
        s.add(0,E,22,f"{{\\an4\\pos(95,352)\\fs54\\1c&HFFFFFF&\\bord0\\shad0{fade}}}{cv['series']}",True)
        y=470
        for ln in cv["head"]:
            sz=130
            while tw(ln,sz)>840 and sz>70: sz-=6
            s.add(0,E,22,f"{{\\an5\\pos(470,{y})\\fs{sz}\\1c&HFFFFFF&\\3c{c(dk)}\\bord8\\shad0\\fscx90\\fscy90\\t(0,200,\\fscx100\\fscy100){fade}}}{ln}",True); y+=150
        for (cx,lab,val,col,oc) in ((235,cv["left"][0],cv["left"][1],"FFFFFF",L),(690,cv["right"][0],cv["right"][1],"FFFFFF",dk)):
            s.add(0,E,22,f"{{\\an5\\pos({cx},1385)\\fs72\\1c&HFFFFFF&\\3c{c(dk)}\\bord5\\shad0{fade}}}{lab}",True)
            sz=170
            while tw(val,sz)>420 and sz>70: sz-=8
            s.add(0,E,23,f"{{\\an5\\pos({cx},1490)\\fs{sz}\\1c{c('FFFFFF')}\\3c{c(dk)}\\bord9\\shad0{fade}}}{val}",True)
        mp=f"{HERE}/mascot/mascot_cover.png"
        if os.path.exists(mp): s.OV.append((mp,470-191,"'720+110*max(0\\,1-t/0.4)'",610,0.0,E,",fade=t=out:st=1.25:d=0.25:alpha=1"))
    def ass(s):
        s.EV=[]; s.OV=[]
        for i in range(len(s.sc)): s.scene(i)
        s.add(0,s.DUR,9,f"{{\\an5\\pos(540,214)\\fs26\\1c{c(s.th['dis'])}\\bord0\\shad0\\alpha&H60&}}{s.V['disclaimer']}",True)
        s.add(0,s.DUR,8,f"{{\\an7\\pos(0,0)\\bord0\\shad0\\1c{c(s.th['acc'])}\\fscx0\\t(0,{int(s.DUR*1000)},\\fscx100)\\p1}}{rect(1080,12)}",True)
        cv=s.V.get("cover")
        if cv and cv.get("layout")=="split": s.cover_split(cv); cv=None
        if cv and cv.get("layout")=="image":
            fo=",fade=t=out:st=1.25:d=0.25:alpha=1"
            s.OV.append((cv["img"],0,0,1920,0.0,1.5,fo))
            s.OV.append((f"{HERE}/mascot/mascot_cover.png",cv.get("mx",60),f"'{cv.get('my',900)}+120*max(0\\,1-t/0.35)'",cv.get("mh",760),0.0,1.5,fo)); cv=None
        if cv:
            E=1.5; fade="\\fad(0,250)"; sc_=cv.get("col","E5192E"); dk=cv.get("bg","14070A")
            s.add(0,E,20,f"{{\\an7\\pos(0,0)\\bord0\\shad0\\1c{c(sc_)}\\p1{fade}}}{rect(1080,1920)}",True)
            w=int(tw(cv["series"],54))+110
            s.add(0,E,21,f"{{\\an7\\pos(60,300)\\bord0\\shad0\\1c&HFFFFFF&\\p1{fade}}}{rr(w,100,50)}",True)
            s.add(0,E,22,f"{{\\an4\\pos(95,352)\\fs54\\1c{c(dk)}\\bord0\\shad0{fade}}}{cv['series']}",True)
            y=450
            for ln in cv["head"]:
                sz=135
                while tw(ln,sz)>840 and sz>70: sz-=6
                s.add(0,E,22,f"{{\\an5\\pos(470,{y})\\fs{sz}\\1c&HFFFFFF&\\3c{c(dk)}\\bord7\\shad0\\fscx90\\fscy90\\t(0,200,\\fscx100\\fscy100){fade}}}{ln}",True); y+=150
            s.add(0,E,22,f"{{\\an5\\pos(470,720)\\fs62\\1c&HFFFFFF&\\3c{c(dk)}\\bord4\\shad0{fade}}}{cv['sub']}",True)
            sz=cv.get("bigsz",300)
            while tw(cv["big"],sz)>820 and sz>110: sz-=10
            s.add(0,E,23,f"{{\\an5\\pos(470,1430)\\fs{sz}\\1c{c('FFD23F')}\\3c{c(dk)}\\bord9\\shad0{fade}}}{cv['big']}",True)
            mp=f"{HERE}/mascot/mascot_cover.png"
            if cv.get("mascot",True) and os.path.exists(mp):
                s.OV.append((mp,470-191,"'770+110*max(0\\,1-t/0.4)'",610,0.0,E,",fade=t=out:st=1.25:d=0.25:alpha=1"))
        head=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: D,{s.th['font']},100,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
        open(f"{s.dir}/v.ass","w",encoding="utf-8").write(head+"\n".join(s.EV)+"\n")
    def frames(s,ts_):
        s.ass()
        for tt in ts_:
            subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i",f"color=c=black:s=1080x1920:r=30:d={s.DUR}","-vf",f"select=eq(n\\,{int(tt*30)}),subtitles={s.dir}/v.ass:fontsdir={FONTS}","-frames:v","1",f"{s.dir}/f{tt}.png"],check=True)
    def build(s):
        s.ass(); n=len(s.sc)
        subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i","anullsrc=r=48000:cl=mono","-t",str(s.gap),f"{s.dir}/gap.wav"],check=True)
        with open(f"{s.dir}/list.txt","w") as f:
            for i in range(n):
                f.write(f"file 't{i}.wav'\n")
                if i<n-1: f.write("file 'gap.wav'\n")
        subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{s.dir}/list.txt","-ar","48000","-ac","1",f"{s.dir}/voice.wav"],check=True)
        raw=f"{s.dir}/raw.mp4"; fin=f"{HERE}/{s.id}_final.mp4"
        D=s.DUR; N=len(s.sc)
        pops="".join(f"[pp{i}]adelay={int(s.t[i]*1000)}|{int(s.t[i]*1000)}[q{i}];" for i in range(1,N))
        fm=("[0]volume=1[b0];[1]volume=1[b1];[2]volume=1[b2];[b0][b1][b2]amix=inputs=3:normalize=0,lowpass=f=600,tremolo=f=0.3:d=0.4,volume=" + ("0" if s.V.get("music") else "0.32") + ","
            f"afade=t=in:d=1,afade=t=out:st={max(D-1.2,0):.2f}:d=1.2[bgm];[3]volume=1.8,afade=t=out:st=0.02:d=0.07,asplit={max(N-1,1)}"+"".join(f"[pp{i}]" for i in range(1,N))+";"+pops+
            "[4]apad=whole_dur=%.2f[vo];[vo][bgm]"%D+"".join(f"[q{i}]" for i in range(1,N))+f"amix=inputs={N+1}:normalize=0[mx]")
        subprocess.run(["ffmpeg","-v","error","-y"]+sum([["-f","lavfi","-i",f"sine=f={fq}:d={D}"] for fq in (110,165,220)],[])+["-f","lavfi","-i","sine=f=900:d=0.09","-i",f"{s.dir}/voice.wav","-filter_complex",fm,"-map","[mx]","-t",str(D),f"{s.dir}/mix.wav"],check=True)
        ins=["-f","lavfi","-i",f"color=c=black:s=1080x1920:r=30:d={s.DUR}","-i",f"{s.dir}/mix.wav"]
        fc=f"[0:v]subtitles={s.dir}/v.ass:fontsdir={FONTS}[b0]"; last="b0"
        for k,ov in enumerate(s.OV):
            im,x,y,H,a0,b0_=ov[:6]; ex=ov[6] if len(ov)>6 else ""
            ins+=["-loop","1","-t",str(s.DUR),"-i",im if os.path.isabs(im) else f"{HERE}/{im}"]
            fc+=f";[{k+2}:v]format=rgba,scale=-1:{H}{ex}[s{k}];[{last}][s{k}]overlay={x}:{y}:enable='between(t,{a0:.2f},{b0_:.2f})'[b{k+1}]"; last=f"b{k+1}"
        fc+=f";[{last}]format=yuv420p[v];[1:a]alimiter=limit=0.89:level=disabled,aresample=48000,apad=whole_dur={s.DUR}[a]"
        subprocess.run(["ffmpeg","-v","error","-y"]+ins+["-filter_complex",fc,"-map","[v]","-map","[a]","-t",str(s.DUR),"-c:v","libx264","-preset","medium","-crf","20","-c:a","aac","-b:a","160k",raw],check=True)
        subprocess.run(["ffmpeg","-v","error","-y","-i",raw,"-c","copy","-movflags","+faststart",fin],check=True)
        subprocess.run(["ffmpeg","-v","error","-y","-i",fin,"-frames:v","1",f"{HERE}/{s.id}_thumb.png"],check=True)
        def st(x):
            ms=int(round(x*1000)); return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
        out=[];k=1
        for i,sc in enumerate(s.sc):
            a=s.t[i]; tot=sum(len(x) for x in sc["say"])
            if not tot: continue
            for x in sc["say"]:
                b=a+s.d[i]*len(x)/tot
                txt=x.replace("उन्नीस सौ तीस","1930")
                out.append(f"{k}\n{st(a)} --> {st(b)}\n{txt}\n"); k+=1; a=b
        open(f"{HERE}/{s.id}.srt","w",encoding="utf-8").write("\n".join(out))
        print("built",fin,s.DUR)
if __name__=="__main__":
    V=json.load(open(sys.argv[1])); K=Kit(V); cmd=sys.argv[2] if len(sys.argv)>2 else "build"
    if cmd not in ("voice","retrim","frames"): sys.path.append(HERE+"/.."); import gate; gate.check(V)
    if cmd=="voice": K.voice()
    elif cmd=="retrim": K.retrim()
    elif cmd=="frames": K.frames([float(x) for x in sys.argv[3:]])
    elif cmd=="all": K.voice(); K=Kit(V); K.build()
    else: K.build()
