"""Verify a recorded local raid, optionally launching both Unity players first."""
import argparse
from pathlib import Path
import re
import subprocess
import time

def evidence(path,role):
    log=path.read_text(errors="replace")
    rows=[r for r in log.splitlines() if r.startswith("RAID_OK ")]
    if len(rows)!=1 or "PROOF_END errors=0" not in log or "PROOF STOP" in log:
        raise ValueError(f"Incomplete trial: {path}")
    fields=dict(re.findall(r"(\w+)=([^ ]+)",rows[0]))
    for key,expected in dict(role=role,gates="4",awards="1",receipts="1",rejoin="1").items():
        if fields.get(key)!=expected:
            raise ValueError(f"{path}: {key}={fields.get(key)}, expected {expected}")
    if int(fields["packets"])<=0 or not fields["voyage"] or int(fields["frame"])<1:
        raise ValueError(f"Invalid session evidence: {path}")
    if role=="guest":
        cut=re.search(r"RAID_INTERRUPT role=guest frame=(\d+)",log)
        if not cut or not 0<int(cut.group(1))<int(fields["frame"]):
            raise ValueError("Missing mid-session interruption")
    return fields["voyage"],fields["frame"]

def check(folder):
    a=evidence(folder/"raid-host.log","host")
    b=evidence(folder/"raid-guest.log","guest")
    if a!=b:raise ValueError(f"Desync {a} != {b}")
    print("PAIR_PASS voyage="+a[0]+" frame="+a[1]+" one receipt per player")

def play(root):
    app=root/"build/Windpost.app/Contents/MacOS/Windpost"
    logs=root/".local"
    clients=[]
    try:
        for role in ("host","guest"):
            folder=logs/("raid-"+role)
            folder.mkdir(exist_ok=True,parents=True)
            cmd=[app,"-screen-width","1024","-screen-height","640","-screen-fullscreen","0",
                 "-logFile",folder.with_suffix(".log"),"--windpost-test","--raid-"+role,"--capture-dir",folder]
            clients.append(subprocess.Popen(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT))
        print("PLAYERS",*(client.pid for client in clients),flush=True)
        deadline=time.monotonic()+300
        for client in clients:
            code=client.wait(timeout=max(1,deadline-time.monotonic()))
            if code:raise RuntimeError(f"Player {client.pid} exited {code}")
    finally:
        for client in clients:
            if client.poll() is None:
                client.terminate()
                try:client.wait(timeout=12)
                except subprocess.TimeoutExpired:
                    client.kill()
                    client.wait(timeout=12)
    check(logs)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--logs",type=Path)
    args=p.parse_args()
    if args.logs:check(args.logs)
    else:play(Path.cwd())
