"""run50.py PORT EFFORT OUT"""
import sys,json,re,time,urllib.request
from q50 import load
port,eff,out=sys.argv[1:4]; U=f"http://127.0.0.1:{port}/v1/"; M=json.load(urllib.request.urlopen(U+"models"))["data"][0]["id"]
s={}; o=[]; tok=0; t0=time.time(); miss=[]
for i,(t,q,a,r) in enumerate(load(),1):
    b={"model":M,"messages":[{"role":"user","content":q+"\nEnd with one line: ANSWER: <answer>"}],"max_tokens":6000,"temperature":0,"reasoning_effort":eff}; t1=time.time()
    try:
        d=json.load(urllib.request.urlopen(urllib.request.Request(U+"chat/completions",json.dumps(b).encode(),{"Content-Type":"application/json"}),timeout=300)); x=d["choices"][0]["message"].get("content") or ""; n=d["usage"]["completion_tokens"]; fin=d["choices"][0]["finish_reason"]
    except Exception as e: x="";n=0;fin="error "+repr(e)[:80]
    f=re.findall(r"ANSWER:[*`\s]*(.+)",x); f=f[-1].replace("**","") if f else ""; g=bool(re.search(r,f)); s.setdefault(t,[0,0]); s[t][0]+=g; s[t][1]+=1; tok+=n
    o.append(dict(n=i,tier=t,q=q,want=a,got=f,ok=g,tokens=n,secs=round(time.time()-t1,1),finish=fin,text=x)); json.dump(o,open(out,"w"),indent=1)
    if not g: miss.append(f"     Q{i} want {a} got {f[:60]!r} {n}tok {fin}")
print(f"  {eff:6} total={sum(v[0] for v in s.values())}/50 "+" ".join(f"{k}={v[0]}/{v[1]}" for k,v in s.items())+f"  {time.time()-t0:.0f}s {tok/50:.0f} tok/question",*miss,sep="\n",flush=True)
