#!/usr/bin/env python3
"""After Kuldeep uploads a Short: python3 upload_done.py <youtube_id> <name> <HH:MM> [date]
 1) upload_dates.json (24h/3-day review timer)  2) upload_log.csv (one row per upload; Ruflo pushes it to Drive as ONE sheet 'Upload Log LATEST')
 3) empties /sdcard/Download/Aaj_7baje_upload (Ruflo must have put the video on Drive '2 Upload ho gaye' FIRST)."""
import sys,json,csv,os,glob,datetime
H=os.path.dirname(os.path.abspath(__file__)); yt,name,tm=sys.argv[1:4]; day=sys.argv[4] if len(sys.argv)>4 else str(datetime.date.today())
f=f"{H}/upload_dates.json"; d=json.load(open(f)); d[yt]=f"{day}T{tm}"; json.dump(d,open(f,"w"))
L=f"{H}/upload_log.csv"; new=not os.path.exists(L)
with open(L,"a",newline="",encoding="utf-8") as o:
    w=csv.writer(o)
    if new: w.writerow(["Date","Time","Video","YouTube link","Drive folder","24h review","3-day review"])
    w.writerow([day,tm,name,f"https://www.youtube.com/shorts/{yt}","2 Upload ho gaye","due","due"])
n=0
for p in glob.glob("/sdcard/Download/Aaj_7baje_upload/*"): os.remove(p); n+=1
print("logged",yt,name,tm,"| cleaned",n,"files")
