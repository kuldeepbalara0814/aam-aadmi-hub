#!/usr/bin/env python3
"""Auto-tracker: public channel page -> views per Short -> track_log.csv (+ review reminders).
Usage: python3 track.py [snapshot|report|due]
 snapshot : fetch youtube.com/@AamAadmiKeKaam/shorts, append (time,id,title,views) to track_log.csv
 report   : latest views per video + growth since previous snapshot
 due      : which videos need 24h / 3-day review (from upload_dates.json)
NOTE: public page gives VIEWS only. 'Stayed to watch' / 'engaged views' exist only in YouTube Studio
(or YouTube Analytics API with OAuth) -> paste those from Studio screenshot into reviews.csv manually."""
import re,sys,json,csv,os,subprocess,datetime,html
H=os.path.dirname(os.path.abspath(__file__)); LOG=f"{H}/track_log.csv"; UP=f"{H}/upload_dates.json"
URL="https://www.youtube.com/@AamAadmiKeKaam/shorts"
def num(s):
    s=s.replace(",","").strip().upper(); m=1
    if s.endswith("K"): m=1000; s=s[:-1]
    elif s.endswith("M"): m=10**6; s=s[:-1]
    elif s.endswith("L") or s.endswith("LAKH"): m=10**5; s=s.rstrip("LAKH")
    try: return int(float(s)*m)
    except: return None
def fetch():
    t=subprocess.run(["curl","-sL","-m","40","-A","Mozilla/5.0","-H","Accept-Language: en-IN",URL],capture_output=True,text=True).stdout
    out={}
    for m in re.finditer(r'"reelWatchEndpoint":\{"videoId":"([\w-]{11})"',t): out.setdefault(m.group(1),{"title":"","views":None})
    for m in re.finditer(r'"accessibilityText":"(.*?)(?:,| )\s*([\d,.]+\s?[KkMm]?|No) views? - play Short"',t):
        pass
    for m in re.finditer(r'"accessibilityText":"([^"]*? ([\d,.]+[KkMm]?|No) views?)[^"]*play Short',t):
        txt=html.unescape(m.group(1)); v=m.group(2)
        # find id nearest after this text
        j=t.find('"videoId":"',m.end()); vid=t[j+11:j+22] if j>0 else None
        if vid in out: out[vid]["title"]=re.sub(r" [\d,.]+[KkMm]? views?$","",txt); out[vid]["views"]=0 if v=="No" else num(v)
    return out
def snapshot():
    d=fetch(); now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M"); new=not os.path.exists(LOG)
    with open(LOG,"a",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        if new: w.writerow(["time","video_id","title","views"])
        for k,v in d.items(): w.writerow([now,k,v["title"],v["views"]])
    print(now,len(d),"videos"); [print(" ",k,v["views"],v["title"][:50]) for k,v in d.items()]
def rows(): return list(csv.DictReader(open(LOG,encoding="utf-8"))) if os.path.exists(LOG) else []
def report():
    r=rows(); last={}; prev={}
    for x in r:
        if x["video_id"] in last: prev[x["video_id"]]=last[x["video_id"]]
        last[x["video_id"]]=x
    for k,x in last.items():
        p=prev.get(k); g=(int(x["views"] or 0)-int(p["views"] or 0)) if p else 0
        print(f'{k} {x["views"]:>6} (+{g}) {x["title"][:55]}')
def due():
    up=json.load(open(UP)) if os.path.exists(UP) else {}
    now=datetime.datetime.now()
    for vid,t in up.items():
        age=(now-datetime.datetime.fromisoformat(t)).total_seconds()/3600
        tag="24h review DUE" if 22<=age<48 else ("3-day review DUE" if 70<=age<96 else "")
        print(vid,f"{age:.0f}h",tag)
if __name__=="__main__":
    c=(sys.argv[1:] or ["snapshot"])[0]; {"snapshot":snapshot,"report":report,"due":due}[c]()
