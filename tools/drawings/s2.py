from paths import *
from s1 import *
NUM={"Base":1,"Rotor cap":2,"Rotor":3,"Drum":4,"Pulley frame":5,"Pulley":6,"Hanger":7,"Cross pin":8,"Motor gear":9,"Shell":10,"Cord spool":11,"Gear motor N20 with encoder":12,"ESP32 board":13,"Motor driver":14,"Screw M3":15,"Ceiling screw":16,"Washer M4":17,"Mirror ball":19,"Cord sleeve":26}
def off(p,i,q):
    c=q.Center().toTuple(); r=math.hypot(c[0],c[1]) or 1; u=(c[0]/r,c[1]/r)
    R=lambda d,z:(u[0]*d,u[1]*d,z)
    if p=="Ceiling screw": return (0,0,30) if i<3 else (0,0,62)
    if p=="Cord sleeve": return (0,0,124)
    if p=="Washer M4": return (0,0,14) if False else ((0,0,-34) if i<3 else ((0,0,156) if i==3 else (0,0,113)))
    if p=="Cord spool": return (0,0,142)
    if p=="Rotor cap": return (0,0,36)
    if p=="Base": return (0,0,0)
    if p=="Gear motor N20 with encoder": return R(34,-66)
    if p=="Motor gear": return R(34,-44)
    if p=="ESP32 board": return R(22,-60)
    if p=="Motor driver": return R(4,-34)
    if p=="Rotor": return (0,0,-92)
    if p=="Drum": return (0,0,-126)
    if p=="Pulley frame": return (0,0,-168)
    if p=="Pulley": return R(26,-168)
    if p=="Hanger": return (0,0,-222)
    if p=="Cross pin": return (44,0,-222)
    if p=="Shell": return (0,0,-262)
    if p=="Mirror ball": return (0,0,-292)
    if p=="Screw M3":
        if i<3: return R(50,-168)
        if i==3: return (0,0,-186)
        if i<10: return (0,0,56)
        if i<16: return (0,0,-188)
        if i<20: return R(30,0)
        if i<22: return R(50,-58)
        return R(34,-262)
# ceiling screws are drawn below the base: they go in from there
def off2(p,i,q):
    if p=="Ceiling screw" and i<3: return (0,0,-58)
    return off(p,i,q)
def explode(ppm,vw=(V(-.964,-1.376,.66),None),skip=()):
    its=[item(p,i,q,off=off2(p,i,q)) for p,i,q in A if p not in skip]; return its,vt.render(its,vw,ppm,lw=1.7)
DV=frame((V(-.964,-1.376,.66),None))[0]
def targets(its,f):
    T={}
    for it in its:
        pd=vt.tess(it["shape"],fa=it.get("fa",28))[0]; P=vt.vtk_to_numpy(pd.GetPoints().GetData())+np.array(it["off"]); P=P[::max(1,len(P)//4000)]; dd=P@DV; P=P[dd>=np.percentile(dd,55)]; q=np.array([f(x) for x in P]); T.setdefault(NUM[it["p"]],[]).append((it["i"],q))
    return T
BOM=[("#","חלק","כמות","חומר / מפרט"),(1,"בסיס",1,"PETG"),(2,"מכסה רוטור",1,"PETG"),(3,"רוטור",1,"PETG"),(4,"תוף",1,"PETG"),(5,"מסגרת גלגלות",1,"PETG"),(6,"גלגלת",3,"PETG"),(7,"מתלה",1,"PETG"),(8,"פין לכדור",1,"PETG"),(9,"גלגל שיניים למנוע",2,"PETG"),(10,"מעטפת",1,"PETG"),(11,"סליל לכבל האבטחה",1,"PETG"),(12,"מנוע N20 עם אנקודר",2,"6V, ‏71 סל״ד"),(13,"לוח ESP32 DevKit",1,"30 פינים"),(14,"דרייבר DRV8833",1,"דו‑ערוצי"),(15,"בורג M3×12",25,"ISO 7380"),(16,"בורג תקרה 4×45",4,"ראש פאן"),(17,"דסקית M4 גדולה",5,"DIN 9021, ‏Ø12"),(18,"דיבל 6×30",4,"לתקרת בטון"),(19,"כדור מראות Ø200",1,"כ‑300 גרם"),(20,"חוט הרמה קלוע",3,"0.8 מ׳ כל אחד"),(21,"כבל אבטחה, ניילון",1,"1.5–2 מ״מ, 0.6 מ׳"),(22,"ספק USB",1,"5V 2A, נשאר בשקע"),(23,"כבל USB לשני חוטים",1,"5V 2A, עד השקע"),(24,"קבל 470µF",1,"10V ומעלה"),(25,"גומי עגול 1 מ״מ",1,"15 ס״מ, שזור בכבל 21"),(26,"שרוול לסליל",1,"PETG"),("א1","אופציה: ספק 5V 2A אטום",1,"במקום 22, רק בקופסה"),("א2","אופציה: קופסת חיבורים",1,"סגורה, כ‑100×100×50")]
def viewsheet2():
    s=Sheet("שרטוט פיצוץ","1:3",2,T); k=1/3.05; its,(im,f,b)=explode(300/25.4*k)
    w,h=(b[2]-b[0])*k,(b[3]-b[1])*k; x0,y0=112-w/2,148-h/2+0; print("explode size",w,h); s.img(im,x0,y0,w,h)
    pp=300/25.4; g=lambda q:(x0+q[0]/pp,y0+q[1]/pp); TT=targets(its,f)
    def ext(n,side,idx=None,frac=.25):
        qs=[q for i,q in TT[n] if idx is None or i in idx]; q=np.vstack(qs); xs=q[:,0]; lo,hi=xs.min(),xs.max(); tx=lo+(hi-lo)*(frac if side=="l" else 1-frac); ym=(q[:,1].min()+q[:,1].max())/2; p=q[np.argmin(np.abs(xs-tx)/(hi-lo+1)+.5*np.abs(q[:,1]-ym)/(np.ptp(q[:,1])+1))]; return g(p)
    want=[(16,[3]),(17,[3]),(11,None),(15,[7]),(2,None),(1,None),(13,None),(14,None),(4,None),(5,None),(7,None),(10,None),(19,None),(16,[2]),(17,[2]),(12,[1]),(9,[1]),(3,None),(6,[2]),(15,[1]),(8,None),(12,[0]),(9,[0]),(15,[22]),(26,None)]
    force={11:"l",2:"r",1:"l",3:"r",4:"l",5:"r",7:"l",10:"r",19:"l",13:"l",14:"l"}
    cols={"l":[],"r":[]}
    for n,ix in want:
        sd=force.get(n)
        if not sd: q=np.vstack([q for i,q in TT[n] if ix is None or i in ix]); sd="l" if g(q.mean(0))[0]<112 else "r"
        if n in(16,17,15) and ix in([3],[7]): sd="l" if n!=17 else "r"
        cols[sd].append((ext(n,sd,ix),n))
    for sd,xb in(("l",20),("r",212)):
        pts=sorted(cols[sd],key=lambda t:t[0][1]); ys2=[p[1] for p,_ in pts]; m=9.4
        for it in range(300):
            for i in range(len(ys2)-1):
                if ys2[i+1]-ys2[i]<m: d=(m-(ys2[i+1]-ys2[i]))/2; ys2[i]-=d; ys2[i+1]+=d
        for (p,n),y in zip(pts,ys2): s.balloon(xb,max(14,min(283,y)),n,*p)
    yb=s.table(232,14,176,BOM,[12,66,16,82],3.9)
    s.notes(232,yb+5,176,"הערות",["18 ו‑20 עד 25 לא מצוירים בפיצוץ. א1 ו‑א2 רק כשאין שקע או מקור 5V אחר.","בורג 15: 6 במכסה, 6 במסגרת, 3 בגלגלות, 4 במנועים, 2 בבקר, 3 במעטפת ו‑1 בפין.","בורג 16: 3 לבסיס ו‑1 במרכז, לכבל האבטחה.","דסקית 17: אחת לכל בורג בסיס, ושתיים בבורג המרכזי, מעל השרוול (26) ומתחתיו. הסליל (11) מסתובב סביב השרוול.","ABS הוא חלופה לכל החלקים המודפסים."],3.6)
    return s
if __name__=="__main__":
    import pickle; s=viewsheet2(); pickle.dump(s,open(BUILD+"sh2.pkl","wb")); pdf([s],BUILD+"s2.pdf")
