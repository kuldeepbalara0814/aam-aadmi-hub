"""Build se pehle ka taala: aaj Hub padha? style 7 din me repeat to nahi?
  python3 gate.py hubread "<hub modifiedTime>"   (Hub padhne ke baad)"""
import csv,json,os,sys,datetime as dt
H=os.path.dirname(os.path.abspath(__file__)); M=H+"/hub_read.json"; today=dt.date.today()
def check(V):
    bad=[]
    try: ok=json.load(open(M))["date"]==str(today)
    except (OSError,ValueError,KeyError): ok=False
    if not ok: bad.append("aaj Hub nahi padha: Drive se 'YouTube Channel Hub.html' (sabse naya) padho, phir gate.py hubread")
    for r in csv.DictReader(open(H+"/style_log.csv")):
        age=(today-dt.date.fromisoformat(r["date"])).days
        if r["video"]!=V["id"] and 0<=age<7 and r["theme"].split()[0]==V["theme"]:
            bad.append(f"style '{V['theme']}' {r['date']} ({r['video']}) me lag chuka")
    if bad: sys.exit("GATE FAIL:\n - "+"\n - ".join(bad))
    n=sum(len(s.get("imgs",[])) for s in V["scenes"])
    if n<2: print(f"GATE WARN: asli screenshot sirf {n} (Hub niyam: kam se kam 2, warna Dost REJECT)")
if __name__=="__main__" and sys.argv[1:2]==["hubread"]:
    json.dump({"date":str(today),"hub_modified":sys.argv[2]},open(M,"w")); print("hub read marked")
