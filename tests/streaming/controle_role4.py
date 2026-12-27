"""Jeu d'essai à partir du fichier local et référence indépendante de Spark."""
import sys, json
from datetime import datetime, timedelta

def read(path):
    with open(path,encoding="utf-8-sig") as f:
        rows = [json.loads(x) for x in f if x.strip()]
    return sorted(rows,key=lambda x:x["recu_a"])

def calculate(rows, stop):
    start = stop-timedelta(minutes=15)
    live, final = {}, {}
    l4 = [0,0]
    for x in rows:
        e = datetime.fromisoformat(x["horodatage"])
        received = datetime.fromisoformat(x["recu_a"]) <= stop
        n, d, line = x["montees"], x["retard_s"], x["code_ligne"]
        if line=="L4" and stop-timedelta(hours=1)<=e<stop:
            l4[1]+=n
            if received:
                l4[0]+=n
        if start<=e<stop:
            for result in ([live,final] if received else [final]):
                a = result.setdefault(line,[0,0,0,0])
                a[0]+=1
                a[1]+=n
                a[2]+=d
                a[3]+=int(abs(d)<=60)
    return live,final,l4

if __name__=="__main__":
    mode,path = sys.argv[1:3]
    rows=read(path)
    stop = datetime.fromisoformat(min(r["horodatage"] for r in rows)).replace(hour=9,minute=0,second=0,microsecond=0)
    if mode=="emit":
        for r in rows:
            if stop-timedelta(minutes=75)<=datetime.fromisoformat(r["recu_a"])<=stop:
                print(json.dumps(r))
        print(json.dumps({"_role4":"fin","recu_a":stop.isoformat()}))
    elif mode=="check":
        s=json.load(sys.stdin)
        live,final,l4=calculate(rows,stop)
        if s["fin"]!=stop.strftime("%Y-%m-%d %H:%M") or s["lignes"]!=live or s["l4"]!=l4[0] or s["tolerance"]!=60:
            raise SystemExit("ECHEC : ecart Spark / reference locale. Attendu : "+str((live,l4[0])))
        a,b=[sum(x[1] for x in t.values()) for t in [live,final]]
        print("OK | Les quatre indicateurs concordent avec la reference locale.")
        print("08:45-09:00 | direct",a,"| consolide",b,"| ecart",b-a)
        print("L4 08:00-09:00 | direct",l4[0],"| consolide",l4[1],"| ecart",l4[1]-l4[0])
    else:
        raise SystemExit("Mode attendu : emit ou check")
