"""usage: bench.py NAME PORT READY_PATH -- server command...   Starts one server, measures it, stops it."""
import sys,json,time,subprocess,urllib.request,re,os,signal
name,port,ready=sys.argv[1:4]; cmd=sys.argv[5:]
base=f"http://127.0.0.1:{port}"
EFF=os.environ.get("EFFORT","low"); N=int(os.environ.get("NTOK","320"))
P={
"code":"Write a Python script that reads `kubectl get pods -A -o json` from stdin and prints pods that are CrashLoopBackOff or OOMKilled with restart counts. Only code.",
"devops":"Write a declarative Jenkinsfile that builds a Docker image, scans it with Trivy (fail on CRITICAL), pushes it, and deploys over SSH with a rollback step. Only the Jenkinsfile.",
"sec":"Explain how to investigate a suspected web shell on an IIS server: which logs, which event IDs, which process trees, and containment steps. Be concrete.",
}
line="Dec 25 10:{:02d}:{:02d} web{} nginx: 10.0.{}.{} \"GET /api/v1/orders/{} HTTP/1.1\" {} {} upstream_time={:.3f}\n"
log="".join(line.format(i//60%60,i%60,i%4,i%250,i*7%250,i*31,[200,200,502,200,404][i%5],i*13%9000,(i%37)/10) for i in range(75))
P["log4k"]="Summarise the failure pattern in this log in 5 bullets.\n"+log
def stat():
    sw=subprocess.run(["sysctl","-n","vm.swapusage"],capture_output=True,text=True).stdout
    fr=subprocess.run(["memory_pressure"],capture_output=True,text=True).stdout.strip().splitlines()[-1]
    return "swap="+re.search(r"used = (\S+)",sw).group(1)+" free="+fr.split()[-1]
def ask(prompt,salt=""):
    body={"model":MODEL,"messages":[{"role":"user","content":salt+prompt}],"max_tokens":N,"temperature":0,"stream":True,"stream_options":{"include_usage":True}}
    if "llama" in name: body["chat_template_kwargs"]={"reasoning_effort":EFF}
    else: body["reasoning_effort"]=EFF
    r=urllib.request.Request(base+"/v1/chat/completions",json.dumps(body).encode(),{"Content-Type":"application/json"})
    t0=time.time(); first=last=None; txt=""; use={}
    with urllib.request.urlopen(r,timeout=240) as f:
        for l in f:
            if not l.startswith(b"data: {"): continue
            d=json.loads(l[6:]); use=d.get("usage") or use
            for c in d.get("choices",[]):
                x=c["delta"]; s=(x.get("content") or "")+(x.get("reasoning_content") or x.get("reasoning") or "")
                if s: last=time.time(); first=first or last; txt+=s
    n=use.get("completion_tokens",0); return dict(ttft=round(first-t0,2),tps=round((n-1)/max(last-first,1e-6),1),n=n,ptok=use.get("prompt_tokens"),txt=txt)
print(f"### {name}  before: {stat()}",flush=True)
lf=open(f"{name}.log","w"); t=time.time(); p=subprocess.Popen(cmd,stdout=lf,stderr=subprocess.STDOUT,start_new_session=True)
try:
    while True:
        if p.poll() is not None: print("SERVER EXITED",open(f"{name}.log").read()[-1500:]); sys.exit(1)
        try:
            if urllib.request.urlopen(base+ready,timeout=3).status==200: break
        except Exception: pass
        if time.time()-t>520: print("TIMEOUT",open(f"{name}.log").read()[-1500:]); sys.exit(1)
        time.sleep(1)
    MODEL=json.load(urllib.request.urlopen(base+"/v1/models"))["data"][0]["id"]
    print(f"ready {time.time()-t:.0f}s {stat()}",flush=True)
    ask("Say hi."); out={}; tps=[]
    for rnd in (1,2):
        for k,v in P.items():
            r=ask(v,salt=f"[run {rnd}] "); out[f"{k}{rnd}"]=r
            if k!="log4k": tps.append(r["tps"])
            print(f"  r{rnd} {k:7} ttft={r['ttft']:6}s decode={r['tps']:5} tok/s out={r['n']} prompt={r['ptok']}",flush=True)
    print(f"  MEAN decode r1={sum(tps[:3])/3:.1f} r2={sum(tps[3:])/3:.1f}  after: {stat()}",flush=True)
    json.dump(out,open(f"{name}.json","w"),indent=1)
finally:
    try: os.killpg(p.pid,signal.SIGTERM); p.wait(20)
    except Exception:
        try: os.killpg(p.pid,signal.SIGKILL)
        except Exception: pass
