import re
E=[("What is the number of usable host addresses in a /26 IPv4 subnet?","62",r"\b62\b"),
("What is the default TCP port for LDAPS?","636",r"\b636\b"),
("Which HTTP status code means Too Many Requests?","429",r"\b429\b"),
("Give the octal mode for rwxr-x---.","750",r"\b0?750\b"),
("Which exit code does a Kubernetes container show when it is killed for exceeding its memory limit?","137",r"\b137\b"),
("Which DNS record type maps a hostname to an IPv6 address?","AAAA",r"\bAAAA\b"),
("Which Windows Security event ID records a failed logon?","4625",r"\b4625\b"),
("Which Windows Security event ID records a successful logon?","4624",r"\b4624\b"),
("Which CWE number is SQL Injection?","89",r"\b89\b"),
("Which CWE number is Cross-site Scripting?","79",r"\b79\b"),
("Which CWE number is Path Traversal (the general 'Improper Limitation of a Pathname to a Restricted Directory')?","22",r"\b22\b"),
("What is the default port of Redis?","6379",r"\b6379\b"),
("What is the default port of PostgreSQL?","5432",r"\b5432\b"),
("Convert binary 11010110 to decimal.","214",r"\b214\b"),
("Convert hexadecimal 0x1F4 to decimal.","500",r"\b500\b"),
("Which git subcommand undoes an earlier commit by creating a new commit?","git revert",r"(?i)\brevert\b"),
("Which Kubernetes workload object runs one copy of a pod on every node?","DaemonSet",r"(?i)daemon ?set"),
("What is the signal number of SIGKILL on Linux?","9",r"\b9\b"),
("On which day of the week does the cron schedule '0 3 * * 0' run?","Sunday",r"(?i)sunday"),
("Which TCP flags are set in the second packet of the three-way handshake?","SYN and ACK",r"(?i)syn.{0,8}ack")]
M=[("How many usable host addresses are in 10.20.0.0/21?","2046",r"\b2,?046\b"),
("Convert the octal permission 4750 to the symbolic form ls -l shows for a regular file (10 characters).","-rwsr-x---",r"-rwsr-x---"),
("Which Windows Security event ID records that a service was installed in the system? Give the Security log ID, not System log 7045.","4697",r"\b4697\b"),
("Which MITRE ATT&CK technique ID is 'Web Shell'? Include the sub-technique.","T1505.003",r"T1505\.003"),
("Which MITRE ATT&CK technique ID is 'Kerberoasting'? Include the sub-technique.","T1558.003",r"T1558\.003"),
("An SLO is 99.95% availability over 30 days. How many minutes of downtime are allowed? One decimal.","21.6",r"\b21\.6\b"),
("A Deployment has replicas: 10, maxSurge: 25%, maxUnavailable: 25%. What is the maximum number of pods that can exist during a rolling update?","13",r"\b13\b"),
("A cron schedule is '15 */6 * * 1-5'. How many times does it run in one full week?","20",r"\b20\b"),
("Decode this base64 string: a3ViZWN0bCBnZXQgc2VjcmV0cw==","kubectl get secrets",r"kubectl get secrets"),
("Encode the text admin:admin in base64 (no trailing newline).","YWRtaW46YWRtaW4=",r"YWRtaW46YWRtaW4="),
("A Postgres server has work_mem=64MB and 200 connections, each running one query with 3 sort nodes. What is the worst-case sort memory in GB (1 GB = 1024 MB)? One decimal.","37.5",r"\b37\.5\b"),
("What is the broadcast address of the network containing 172.16.45.77/20?","172.16.47.255",r"\b172\.16\.47\.255\b"),
("With umask 027, what octal mode does a newly created regular file get by default?","640",r"\b0?640\b"),
("A Kubernetes HPA has 4 current replicas, average CPU utilisation 90% and target 60%. How many replicas does it compute?","6",r"\b6\b"),
("A Prometheus counter has consecutive samples 100, 200, 50, 150. Allowing for counter resets but ignoring extrapolation, what is the total increase?","250",r"\b250\b"),
("Which CWE number is Deserialization of Untrusted Data?","502",r"\b502\b"),
("What is the CVSS 3.1 base score of AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H?","9.8",r"\b9\.8\b"),
("Which Windows Security event ID records that a scheduled task was created?","4698",r"\b4698\b"),
("What does this print? printf 'a b c\\nd e f\\n' | awk '{s=s $NF} END{print s}'","cf",r"\bcf\b"),
("A pod has one container with requests cpu 100m and memory 128Mi, and only a memory limit of 256Mi. What is its Kubernetes QoS class?","Burstable",r"(?i)burstable")]
H=[("What is the CVSS 3.1 base score of AV:N/AC:H/PR:L/UI:R/S:C/C:L/I:L/A:N?","CVSS",None),
("An SLO is 99.5% over 30 days. An alert should fire when 2% of the monthly error budget is used in 1 hour. What constant error rate, in percent, over that hour does this correspond to? One decimal.","7.2",r"\b7\.2\b"),
("What is the minimum number of CIDR blocks that exactly covers 10.0.0.5 through 10.0.0.30 inclusive, with no extra addresses?","CIDR",None),
("What does this bash script print? Give all output on one line, separated by spaces.\nx=5; (x=10; echo $x); echo $x; g(){ echo $x; }; f(){ local x=7; g; }; f; echo ${x:+y}${z:-n}","BASH",None),
("A Prometheus classic histogram has cumulative bucket rates le=0.1: 20, le=0.5: 60, le=1: 90, le=+Inf: 100. What does histogram_quantile(0.8, ...) return? Three decimals.","0.833",r"\b0?\.833"),
("These hex bytes were XORed with the single-byte key 0x2A. What is the original ASCII text? XORHEX","XOR",None),
("Two load balancers in parallel (99% available each, one is enough) sit in front of a 3-node cluster that needs at least 2 nodes up (95% each), which uses one database (99.9%). Failures are independent. What is the overall availability in percent, two decimals?","AVAIL",None),
("In RSA with p=59, q=83 and e=15, what is the smallest positive private exponent d modulo (p-1)(q-1)?","RSA",None),
("Using EUI-64, what is the IPv6 link-local address of an interface with MAC 00:1A:2B:3C:4D:5E? Use compressed lower-case form.","fe80::21a:2bff:fe3c:4d5e",r"(?i)fe80::21a:2bff:fe3c:4d5e"),
("A pod has two app containers requesting 200m and 300m CPU. Its initContainers, in order, are: a sidecar with restartPolicy: Always requesting 100m, then a normal init container requesting 700m, then a normal init container requesting 400m. Pod overhead is 50m. What effective CPU request, in millicores, does the scheduler use?","850",r"\b850 ?m?\b")]
def key():
    import ipaddress as ip,subprocess,math
    def cvss(v):
        d=dict(x.split(":") for x in v.split("/")); ch=d["S"]=="C"
        w={"AV":{"N":.85,"A":.62,"L":.55,"P":.2},"AC":{"L":.77,"H":.44},"PR":{"N":.85,"L":.68 if ch else .62,"H":.5 if ch else .27},"UI":{"N":.85,"R":.62}}; c={"H":.56,"L":.22,"N":0}
        iss=1-math.prod(1-c[d[k]] for k in "CIA"); im=7.52*(iss-.029)-3.25*(iss-.02)**15 if ch else 6.42*iss; ex=8.22*math.prod(w[k][d[k]] for k in w)
        if im<=0: return 0
        i=round(min((1.08 if ch else 1)*(im+ex),10)*100000); return i/100000 if i%10000==0 else (i//10000+1)/10
    assert cvss("AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H")==9.8 and cvss("AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N")==6.1
    a={"CVSS":str(cvss("AV:N/AC:H/PR:L/UI:R/S:C/C:L/I:L/A:N")),"CIDR":str(len(list(ip.summarize_address_range(ip.ip_address("10.0.0.5"),ip.ip_address("10.0.0.30")))))}
    a["BASH"]=" ".join(subprocess.run(["bash","-c",H[3][0].split("\n",1)[1]],capture_output=True,text=True).stdout.split())
    a["XOR"]="audit-policy.yaml"; a["AVAIL"]=f"{100*(1-.01**2)*(3*.95**2*.05+.95**3)*.999:.2f}"; a["RSA"]=str(pow(15,-1,58*82)); return a
def load():
    k=key(); hx=" ".join(f"{ord(c)^0x2A:02x}" for c in k["XOR"]); o=[]
    for t,S in(("easy",E),("medium-hard",M),("extreme",H)):
        for q,a,r in S:
            if r is None: a=k[a]; r=r"(?<![\d.])"+re.escape(a)+r"(?!\d)"
            q=q.replace("XORHEX",hx); assert re.search(r,a),(q,a,r); o.append((t,q,a,r))
    return o
if __name__=="__main__":
    L=load(); print(len(L),[sum(x[0]==t for x in L) for t in("easy","medium-hard","extreme")])
    import base64,ipaddress as ip
    assert base64.b64encode(b"admin:admin").decode()=="YWRtaW46YWRtaW4=" and str(ip.ip_network("172.16.45.77/20",strict=False).broadcast_address)=="172.16.47.255" and .0005*30*1440-21.6<1e-9 and 0b11010110==214
    for x in L[40:]: print(x[2],"<-",x[1][:95].replace("\n"," "))
