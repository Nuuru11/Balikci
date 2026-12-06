#!/usr/bin/env python3
"""Offline human-move agreement on held-out PGN; never used in live play."""
import argparse, json, math, random, subprocess, pathlib
import chess, chess.pgn
p=argparse.ArgumentParser()
p.add_argument("pgn")
p.add_argument("--samples",type=int,default=1000)
p.add_argument("--min-elo",type=int,default=1500)
p.add_argument("--max-elo",type=int,default=1800)
p.add_argument("--time-control",default="60+0")
p.add_argument("--ms",type=int,default=500)
p.add_argument("--max-games",type=int,default=50000)
a=p.parse_args()
if a.samples<1 or a.ms<1 or a.max_games<1 or a.min_elo>a.max_elo:p.error("invalid parameters")
rng=random.Random(7); pool=[];eligible=0;seen=0
with open(a.pgn,encoding="utf-8",errors="replace") as f:
    for _ in range(a.max_games):
        g=chess.pgn.read_game(f)
        if g is None:break
        h=g.headers
        if g.errors or h.get("Variant","Standard")!="Standard" or h.get("TimeControl")!=a.time_control or h.get("WhiteTitle")=="BOT" or h.get("BlackTitle")=="BOT":continue
        try:
            if not all(a.min_elo<=int(h[k])<=a.max_elo for k in ("WhiteElo","BlackElo")):continue
        except (KeyError,ValueError):continue
        b=g.board();hist=[];positions=[]
        for m in g.mainline_moves():
            if len(hist)>=16 and b.legal_moves.count()>1:
                positions.append(dict(fen=b.fen(en_passant="fen"),hist=hist[:],human=m.uci()))
            hist.append(m.uci());b.push(m)
        if not positions:continue
        eligible+=1;q=rng.choice(positions);seen+=1
        if len(pool)<a.samples:pool.append(q)
        else:
            j=rng.randrange(seen)
            if j<a.samples:pool[j]=q
if not pool:raise SystemExit("No eligible positions")
root=pathlib.Path(__file__).resolve().parent.parent
js=r"""
const fs=require('fs'),rl=require('readline');const mod={exports:{}};
new Function('module',fs.readFileSync('balikci-v07.html','utf8').match(/<script>([\s\S]*?)<\/script>/)[1])(mod);
const e=mod.exports,model={schema:'balikci-v04',games:800,lessons:10549,weights:[0.062207827394622627,0.12666192662917453,-0.6201248946637326,-0.21669296006888172,-0.5790053094399952,0.3984071033316813,0.05472795520358384,-0.0199137286811349,-0.27695533504835584]};
rl.createInterface({input:process.stdin}).on('line',l=>{try{const q=JSON.parse(l),s=e.fen(q.fen),r=e.engineTask({s,hist:q.hist,model,experience:e.emptyExperience(),settings:{ms:q.ms,nodes:1000000,minDepth:6,maxDepth:10,strictDepth:false}});console.log(JSON.stringify({uci:r.uci,depth:r.depth}));}catch(err){console.log(JSON.stringify({error:String(err)}));}});
"""
proc=subprocess.Popen(["node","-e",js],cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
hits=0
try:
    for q in pool:
        proc.stdin.write(json.dumps({"fen":q["fen"],"hist":q["hist"],"ms":a.ms})+"\n");proc.stdin.flush()
        r=json.loads(proc.stdout.readline())
        if "error" in r:raise RuntimeError(r["error"])
        hits+=r["uci"]==q["human"]
finally:
    proc.stdin.close();proc.terminate();proc.wait()
n=len(pool);x=hits/n;z=1.96;den=1+z*z/n;center=(x+z*z/(2*n))/den;margin=z*math.sqrt(x*(1-x)/n+z*z/(4*n*n))/den
print(json.dumps(dict(samples=n,eligible_games=eligible,matches=hits,top1_pct=round(100*x,2),approx_wilson_interval_pct=[round(100*(center-margin),2),round(100*(center+margin),2)],elo_band=[a.min_elo,a.max_elo],time_control=a.time_control,engine_ms=a.ms,limitations="One non-forced position after 16 plies per game; no opponent profile or experience memory; assumes human-only PGN; interval ignores correlations; not a probability of human identity."),indent=2))
