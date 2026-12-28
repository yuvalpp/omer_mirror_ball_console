from paths import *
from model import *; from sheet import *
A=bodies(STEP+"orbit-3.1-docked.step"); B=bodies(STEP+"orbit-3.1-lowered.step"); T=12
def viewsheet1():
    s=Sheet("שרטוט הרכבה כללי","1:2.5",1,T); k=1/2.5; ppm=300/25.4*k
    X=[70,185,310]; top=46
    # 1 docked
    def put(items,cx,vw="front",lines=[]):
        vt.extra_lines[:]=lines; im,f,b=vt.render(items,vw,ppm,lw=1.6); vt.extra_lines[:]=[]; w,h=(b[2]-b[0])*k,(b[3]-b[1])*k; s.img(im,cx+b[0]*k,top-b[3]*k,w,h)
    def ceil(cx):
        s.line(cx-48,top,cx+48,top,.5); s.o.append(f'<rect x="{cx-48}" y="{top-16}" width="96" height="16" fill="url(#hA)" opacity=".28"/>')
    for cx in X[:3]: ceil(cx)
    put([item(p,i,q) for p,i,q in A],X[0])
    # section
    it=[]
    for p,i,q in A:
        bb=q.BoundingBox()
        if p in("Ceiling screw","Cord spool","Cross pin","Washer M4","Screw M3","Gear motor N20 with encoder"):
            if bb.ymax<-.01 : continue
            it.append(item(p,i,q)); continue
        if p in("Base","Rotor","Rotor cap","Drum","Pulley frame","Hanger","Shell"):
            it.append(item(p,i,cut(q,0)))
        elif p=="Mirror ball": it.append(item(p,i,q))
        elif bb.ymin>-1: it.append(item(p,i,q))
    put(it,X[1]); 
    for p,i,q in A:
        if p in("Base","Rotor","Rotor cap","Drum","Pulley frame","Hanger","Shell"):
            for f in secfaces(q): s.o.append('<path fill-rule="evenodd" fill="url(#hC)" stroke="#111" stroke-width=".22" d="'+"".join("M"+"L".join(f"{X[1]+x*k:.2f},{top-z*k:.2f}" for x,z in L)+"Z" for L in f)+'"/>')
    # deployed
    zh=-49.1-202.46
    L=[(q,(.1,.1,.1),2.5) for q in liftlines(zh+4)]
    n=24; cord=[(0+3*math.sin(i/n*math.pi*3)*(i/n)*(1-i/n)*2,0,-5+(-236.8+5)*i/n) for i in range(n+1)]
    put([item(p,i,q) for p,i,q in B],X[2],lines=L+[(cord,(.85,.3,.15),2.5)])
    for cx in X: s.cl(cx,top-18,cx,top+(262 if cx!=X[2] else 464)*k)
    yb=top+251.75*k
    s.dimh(X[0]-100*k,X[0]+100*k,yb+9,top+152*k,top+152*k,"Ø200"); s.dimh(X[0]-98*k,X[0]+98*k,top-22,top,top,"Ø196")
    s.dimv(top,yb,X[0]-50,X[0]-48,X[0],"252"); s.dimv(top,top+80*k,X[0]+47,X[0]+40,X[0]+33,"80")
    s.dimv(top,top+454.2*k,X[2]+56,X[2]+48,X[2],"454"); s.dimv(yb,top+454.2*k,X[2]+46,X[2],X[2],"202.5"); s.line(X[2],yb,X[2]+47,yb,.15,"#777","2 1")
    for cx,t in zip(X,("מצב עגון","חתך דרך הציר, מצב עגון","מצב מורד")): s.text(cx,18 if cx!=X[0] else 14,t,4.6,w=600)
    s.lead(X[2]+50.85*.79*k,top+60*k+20,X[2]-54,top+58,"שלושה חוטי הרמה",3.1,"left"); s.lead(X[2],top+150*k,X[2]-54,top+74,"כבל אבטחה",3.1,"left",True)
    s.notes(14,176,222,"נתונים ראשיים",["מהלך אנכי 202.5 מ״מ. תוף ברדיוס 40 מ״מ, סיבוב של 290° לכל המהלך.","מסה תלויה: כדור כ‑300 גרם ומתלה כ‑45 גרם. ראה רשימת חלקים למסה הכוללת.","הזנה: 5V, לפחות 2A. בקר ESP32, דרייבר DRV8833 ושני מנועי N20 עם אנקודר.","כל הברגים בפלסטיק: M3×12, ראש עדשה, 25 יחידות.","כבל האבטחה תלוי בבורג תקרה משלו, ואף חלק מודפס לא נושא אותו.","המידות מהמודל. אב הטיפוס עדיין לא נבנה: מדוד את הכדור, המנועים ולוח הבקר לפני ההדפסה."],3.6)
    # where the supply sits
    y0,xw,xd=236,34,196; s.text(222,231,"התקנה בחדר: הספק מחוץ למכשיר (סכמטי)",4,"right",w=600)
    s.line(xw,y0,250,y0,.6); s.line(xw,y0,xw,284,.6); s.o.append(f'<rect x="{xw}" y="{y0-4}" width="{250-xw}" height="4" fill="url(#hA)" opacity=".3"/><rect x="{xw-5}" y="{y0-4}" width="5" height="{288-y0}" fill="url(#hA)" opacity=".3"/>')
    s.o.append(f'<path d="M{xd-10},{y0} h20 v5 q0,4 -4,4 h-12 q-4,0 -4,-4 z" fill="#ece8df" stroke="#111" stroke-width=".35"/><circle cx="{xd}" cy="{y0+16.5}" r="10" fill="#cfdae0" stroke="#111" stroke-width=".35"/><path d="M{xd-10},{y0} h20 v5 q0,4 -4,4 h-12 q-4,0 -4,-4 z" fill="#ece8df" stroke="#111" stroke-width=".35"/>')
    s.o.append(f'<polyline points="{xd-10},{y0+1.6} {xw+3},{y0+1.6} {xw+3},{y0+33}" fill="none" stroke="#cf2a1e" stroke-width=".9"/><rect x="{xw}" y="{y0+31}" width="2" height="12" fill="#fff" stroke="#111" stroke-width=".35"/><rect x="{xw+2}" y="{y0+32.5}" width="8" height="9" rx="1" fill="#f1f4f5" stroke="#111" stroke-width=".35"/>')
    s.lead(xw+10,y0+37,60,y0+37,"22 ספק USB בשקע, 230V נשארים כאן",3.4,"right",True); s.lead(90,y0+1.6,100,y0+14,"23 כבל 5V בתעלה לאורך התקרה והקיר",3.4,"right",True); s.lead(xd-10,y0+1.6,xd-20,y0+25,"נכנס בחריץ המעטפת וקשור לבסיס בחוט (20)",3.4,"left",True)
 
    xb=232; s.raw(f'<rect x="{xb-9}" y="{y0}" width="18" height="8" rx="1" fill="#f7dcb8" stroke="#111" stroke-width=".35"/><line x1="{xb-9}" y1="{y0+3}" x2="{xd+10}" y2="{y0+3}" stroke="#e07b00" stroke-width=".9" stroke-dasharray="2 1.2"/>')
    s.text(xb,y0+13,"אופציה, במקום 22:",3.2,w=600); s.text(xb,y0+18,"ספק א1 בקופסה א2",3.2); s.text(xb,y0+23,"230V: חשמלאי בלבד",3.2)
    return s
if __name__=="__main__":
    import pickle; s=viewsheet1(); pickle.dump(s,open(BUILD+"sh1.pkl","wb")); pdf([s],BUILD+"s1.pdf")
