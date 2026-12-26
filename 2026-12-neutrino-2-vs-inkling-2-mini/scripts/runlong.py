"""runlong.py PORT EFFORT OUT [LIMIT]: the 50 questions, streamed, 32K answer limit; stops early only on verbatim repetition."""
import sys,json,re,time,urllib.request
from q50 import load
port,eff,out=sys.argv[1:4]; LIM=int(sys.argv[4]) if len(sys.argv)>4 else 32000
U=f"http://127.0.0.1:{port}/v1/"; M=json.load(urllib.request.urlopen(U+"models"))["data"][0]["id"]
def looping(s):
    if len(s)<8000: return False
    z=re.sub(r"\d+","#",s[-30000:])  # also catches counting: 'CWE-4673? CWE-4674? ...'
    return any(s[-20000:].count(s[-w:])>=m for w,m in((300,5),(80,25))) or z.count(z[-60:])>=100
def ask(q):
    b={"model":M,"messages":[{"role":"user","content":q+"\nEnd with one line: ANSWER: <answer>"}],"max_tokens":LIM,"temperature":0,"reasoning_effort":eff,"stream":True,"stream_options":{"include_usage":True}}
    th=x="";n=c=0;fin="?"
    with urllib.request.urlopen(urllib.request.Request(U+"chat/completions",json.dumps(b).encode(),{"Content-Type":"application/json"}),timeout=300) as f:
        for l in f:
            if not l.startswith(b"data: {"): continue
            d=json.loads(l[6:]); n=(d.get("usage") or {}).get("completion_tokens",n)
            for ch in d.get("choices",[]):
                e=ch["delta"]; th+=e.get("reasoning_content") or e.get("reasoning") or ""; x+=e.get("content") or ""; fin=ch.get("finish_reason") or fin
            c+=1
            if c%200==0 and (looping(th) or looping(x)): fin="LOOP"; break
    return x,th,n or c,fin
if __name__=="__main__":
    import os
    s={}; o=json.load(open(out)) if os.path.exists(out) else []; miss=[]; t0=time.time(); have=len(o)
    for y in o:
        s.setdefault(y['tier'],[0,0]); s[y['tier']][0]+=y['ok']; s[y['tier']][1]+=1
        if not y['ok']: miss.append(f"     Q{y['n']} want {y['want']} got {y['got'][:60]!r} {y['tokens']}tok {y['finish']}")
    for i,(t,q,a,r) in enumerate(load(),1):
        if i<=have: continue
        t1=time.time()
        try: x,th,n,fin=ask(q)
        except Exception as e: x=th="";n=0;fin="error "+repr(e)[:80]
        f=re.findall(r"ANSWER:[*`\s]*(.+)",x); f=f[-1].replace("**","") if f else ""; g=bool(re.search(r,f)); s.setdefault(t,[0,0]); s[t][0]+=g; s[t][1]+=1
        o.append(dict(n=i,tier=t,q=q,want=a,got=f,ok=g,tokens=n,secs=round(time.time()-t1,1),finish=fin,text=x,think=th)); json.dump(o,open(out,"w"),indent=1)
        if not g: miss.append(f"     Q{i} want {a} got {f[:60]!r} {n}tok {fin}")
    print(f"  {eff} limit={LIM} total={sum(v[0] for v in s.values())}/50 "+" ".join(f"{k}={v[0]}/{v[1]}" for k,v in s.items())+f"  {sum(y['secs'] for y in o):.0f}s",*miss,sep="\n",flush=True)
