from dwglib import *; import vt, cadquery as cq
teal=(.27,.60,.64); COL={"Base":(.90,.915,.905),"Drum":(.90,.68,.28),"Rotor":teal,"Rotor cap":(.38,.68,.71),"Pulley frame":(.33,.64,.67),"Pulley":(.95,.94,.9),"Hanger":teal,"Cross pin":(.88,.42,.28),"Motor gear":(.88,.42,.28),"Cord spool":(.88,.42,.28),"Shell":(.96,.945,.91),"Mirror ball":(.84,.89,.92),"Cord sleeve":(.93,.91,.87),"ESP32 board":(.24,.52,.38),"Motor driver":(.62,.28,.33),"Gear motor N20 with encoder":(.68,.72,.75),"Screw M3":(.78,.81,.83),"Ceiling screw":(.66,.70,.73),"Washer M4":(.78,.81,.83)}
def bodies(path):
    out=[];cnt={}
    for n,p,s in load(path):
        i=cnt.get(p,0); cnt[p]=i+1; out.append((p,i,s))
    return out
def item(p,i,s,**k): 
    d=dict(shape=s,color=COL[p],p=p,i=i); 
    if p=="Mirror ball": d["fa"]=6
    d.update(k); return d
# lines and cord geometry (mm)
def liftlines(z_h):
    r=50.85;o=[]
    for k in range(3):
        a=math.atan2(31.4,40)+2*math.pi*k/3; o.append([(r*math.cos(a),r*math.sin(a),-30.3),(r*math.cos(a),r*math.sin(a),z_h)])
    return o
