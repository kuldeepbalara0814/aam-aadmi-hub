#!/usr/bin/env python3
"""Views snapshot -> TRACKER.md (with title checks) -> push public hub. Run: python3 hub_publish.py"""
import csv,os,re,subprocess,datetime,shutil,tempfile,glob
B=os.path.dirname(os.path.abspath(__file__)); H="/data/data/com.termux/files/home/.ssh"
env=dict(os.environ,GIT_SSH_COMMAND=f"ssh -i {H}/id_ed25519_github -o IdentitiesOnly=yes -o UserKnownHostsFile={H}/known_hosts")
subprocess.run(["python3",f"{B}/track.py","snapshot"],check=True,stdout=subprocess.DEVNULL)
hist={}
for r in csv.DictReader(open(f"{B}/track_log.csv",encoding="utf-8")): hist.setdefault(r["video_id"],[]).append(r)
latest=max(h[-1]["time"] for h in hist.values())
L=["# Tracker",f"Aakhri jaanch: {latest} (public views; 'stayed %' sirf YouTube Studio me milta hai)","","| Video | Views | Pichhli jaanch se | Title me kami |","|---|---|---|---|"]
for v,h in sorted(hist.items(),key=lambda x:-int(x[1][-1]["views"] or 0)):
    t=h[-1]["title"].rstrip(",").strip(); now=int(h[-1]["views"] or 0)
    old=int(h[-2]["views"] or 0) if len(h)>1 else now
    bad=[]
    if "#shorts" not in t.lower(): bad.append("#shorts nahi")
    base=re.sub(r"\s*#\S+","",t).strip()
    if len(base)>55: bad.append(f"lamba ({len(base)} akshar)")
    if len(re.findall(r"#\S+",t))>2: bad.append("hashtag zyada")
    L.append(f"| [{base[:40].replace('|',' ')}](https://youtube.com/shorts/{v}) | {now} | +{now-old} | {', '.join(bad) or 'theek'} |")
tmp=tempfile.mkdtemp()
subprocess.run(["git","clone","-q","git@github.com:kuldeepbalara0814/aam-aadmi-hub.git",tmp],env=env,check=True)
shutil.copytree(f"{B}/hubrepo/scripts",f"{tmp}/scripts",dirs_exist_ok=True)
for f in glob.glob(f"{B}/hubrepo/*.md"):
    if not f.endswith(("TEST.md","TRACKER.md")): shutil.copy(f,tmp)
open(f"{tmp}/TRACKER.md","w",encoding="utf-8").write("\n".join(L)+"\n")
g=lambda *a:subprocess.run(["git","-C",tmp,"-c","user.name=Ruflo","-c","user.email=kuldeepbalara0814@users.noreply.github.com",*a],env=env,check=True)
g("add","-A")
if subprocess.run(["git","-C",tmp,"diff","--cached","--quiet"]).returncode: g("commit","-q","-m",f"hub update {latest}"); g("push","-q")
shutil.rmtree(tmp); print("\n".join(L))
