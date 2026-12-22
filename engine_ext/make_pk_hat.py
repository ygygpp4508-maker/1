# -*- coding: utf-8 -*-
"""28편 인물 창의 pk_cast.tricorn (pk_maru_king 모자) 메시를 pk_tex/hat.json 으로 뽑음. pk_cast.py 와 gp_cast.py 묶음이 있는 폴더에서 실행. 렌더할 때는 필요 없음.
    python make_pk_hat.py <hat.json>"""
import json,sys
import pk_cast as C
sp=C.PK_CAST["pk_maru_king"]; off=max(0.09,min(0.2,C.hat_off(sp)))
M=C.tricorn(off); print("off",off)
out=[]
import numpy as np
A=np.vstack([np.array(g["verts"],float) for g,c in M]);lo,hi=A.min(0),A.max(0);print(lo,hi)
def infl(g,e=0.012):   # 금 테만 e 만큼 부풀려 챙 면과 확실히 띄움
    V=np.array(g["verts"],float);F=np.array(g["faces"]);n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V)
    for i in range(3): np.add.at(N,F[:,i],n)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    c=V.reshape(-1,14,3).mean(1).repeat(14,0) if len(V)%14==0 else V
    s=np.sign(((V-c)*N).sum()) or 1
    return dict(verts=(V+N*e*s).tolist(),faces=g["faces"])
GV=np.array([g for g,c in M if c.upper()=="#F2B63A"][0]["verts"],float).reshape(-1,14,3).mean(1)          # 금 테 가운데 선
def cut(g):   # NEAR: 금 테 속에 완전히 묻힌 챙 끝 면을 뺌 (금 테와 나란히 붙는 면이 없게)
    V=np.array(g["verts"],float);d=np.array([np.linalg.norm(GV-v,axis=1).min() for v in V])
    return dict(verts=g["verts"],faces=[f for f in g["faces"] if not all(d[i]<0.076 for i in f)])
M=[(cut(g) if c.upper()=="#27446E" else g,c) for g,c in M]
G0=[g for g,c in M if c.upper()=="#F2B63A"][0]
M=[(infl(g) if c.upper()=="#F2B63A" else g,c) for g,c in M]
for g,c in M:
    out.append(dict(color=c,v=[[round(float(-v[0]),4),round(float(-v[2]),4),round(float(v[1]-lo[1]),4)] for v in g["verts"]],f=[[int(i) for i in f] for f in g["faces"]]))
q=infl(G0,0.032)                                             # 작은 손 소품용: 금 테를 조금 더 도톰하게
[p for p in out if p["color"].upper()=="#F2B63A"][0]["v_small"]=[[round(float(-v[0]),4),round(float(-v[2]),4),round(float(v[1]-lo[1]),4)] for v in q["verts"]]
json.dump(dict(width=float(hi[0]-lo[0]),height=float(hi[1]-lo[1]),parts=out),open(sys.argv[1],"w"),separators=(",",":"))
