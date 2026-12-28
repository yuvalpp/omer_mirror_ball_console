from paths import *
from s1 import *
KEEP=("Ceiling screw","Cross pin","Washer M4","Screw M3","Gear motor N20 with encoder","Pulley")
CUT=("Base","Rotor","Rotor cap","Drum","Pulley frame","Hanger","Shell","Cord spool","Cord sleeve")
HP={"Base":"hA","Rotor":"hB","Rotor cap":"hA","Drum":"hA","Pulley frame":"hB","Hanger":"hA","Shell":"hB","Cord spool":"hB","Cord sleeve":"hA"}
def section(s,k,cx,top,box,hs=1.0,lw=2.2,cord=None):
    it=[]
    for p,i,q in A:
        bb=q.BoundingBox()
        if p in KEEP:
            if bb.ymax<-.01: continue
            it.append(item(p,i,q))
        elif p in CUT: it.append(item(p,i,cut(q,0)))
        elif p=="Mirror ball": it.append(item(p,i,q))
        elif bb.ymin>-1: it.append(item(p,i,q))
    vt.extra_lines[:]=cord or []
    im,f,b=vt.render(it,"front",300/25.4*k,box=box,lw=lw); vt.extra_lines[:]=[]
    x0,y0,x1,y1=b; cid=f"c{len(s.defs)}"; s.defs.append(f'<clipPath id="{cid}"><rect x="{cx+x0*k}" y="{top-y1*k}" width="{(x1-x0)*k}" height="{(y1-y0)*k}"/></clipPath>')
    s.img(im,cx+x0*k,top-y1*k,(x1-x0)*k,(y1-y0)*k); s.raw(f'<g clip-path="url(#{cid})">')
    for p,i,q in A:
        if p in CUT:
            for F_ in secfaces(q): s.raw(f'<path fill-rule="evenodd" fill="url(#{HP[p]})" stroke="#111" stroke-width=".32" d="'+"".join("M"+"L".join(f"{cx+x*k:.2f},{top-z*k:.2f}" for x,z in L)+"Z" for L in F_)+'"/>')
    s.raw("</g>")
def viewsheet3():
    s=Sheet("חתך במנגנון ופרט כבל האבטחה","1:1, ‏2:1",3,T)
    # A: 1:1 section
    k=1.0; cx,top=112,55; section(s,k,cx,top,(-103,-92,103,37)); 
    s.raw(f'<rect x="{cx-103}" y="{top-22}" width="206" height="22" fill="url(#hA)" opacity=".22"/>'); s.line(cx-103,top,cx+103,top,.6); s.cl(cx,top-32,cx,top+92)
    s.text(cx,14.5,"חתך דרך הציר, מצב עגון, 1:1",4.6,w=600)
    P=lambda x,z:(cx+x*k,top-z*k)
    yl=top+112
    lab=[(-90,-2,"1 בסיס"),(-97.2,-60,"10 מעטפת"),(-50,-17.5,"4 תוף"),(-45,-11,"3 רוטור"),(-46,-37,"5 מסגרת גלגלות"),(-30,-46,"7 מתלה"),(6,-38.2,"8 פין לכדור"),(29,-4,"2 מכסה רוטור"),(22,-9,"15 בורג M3×12"),(13,-32,"15 נעילת הפין")]
    left=[l for l in lab if l[0]<0]; right=[l for l in lab if l[0]>=0]
    pass
    # labels in a row underneath, leaders straight up
    order=sorted(lab,key=lambda l:l[0]); n=len(order); xs=[cx-86+ i*184/(n-1) for i in range(n)]
    for j,((x,z,t),lx) in enumerate(zip(order,xs)):
        px,py=P(x,z); ty=yl+(0 if j%2==0 else 8); s.line(px,py,lx,ty-4.2,.2); s.raw(f'<circle cx="{px}" cy="{py}" r=".8" fill="#fff" stroke="#111" stroke-width=".3"/>'); s.text(lx,ty,t,3.5,w=600)
    s.dimv(top,top+49.1,cx+106,cx+48,cx+47,"49.1"); s.dimv(top,top+80,cx+113,cx+98,cx+82,"80")
    # B: 2:1 cord detail
    k2=2.0; cx2,top2=322,64; g=[(0,0,-5)]
    cord=[]
    import random
    # slack cord piled in the basket
    for i in range(300):
        t=i/299; a=t*2.6*2*math.pi; r=5+9.2*min(1,t*4)*(1 if t<.85 else (1-t)/.15*.9+.1); z=-5-10*min(1,t*3.2) if t<.31 else -15-6.5*(t-.31)/.69; cord.append((r*math.cos(a),max(.2,r*math.sin(a)*.5+6),z))
    cord=[(3.8,3,-4.6)]+cord+[(0,3,-23),(0,2,-27),(0,1,-33)]
    section(s,k2,cx2,top2,(-26,-52,26,20),lw=2.6,cord=[(cord,(.80,.22,.10),7)])
    s.raw(f'<rect x="{cx2-52}" y="{top2-30}" width="104" height="30" fill="url(#hA)" opacity=".22"/>'); s.line(cx2-52,top2,cx2+52,top2,.6); s.cl(cx2,top2-38,cx2,top2+106)
    s.text(cx2,14.5,"פרט: כבל האבטחה, 2:1",4.6,w=600)
    Q=lambda x,z:(cx2+x*k2,top2-z*k2)
    for (x,z),(tx,ty),t in (((1.5,14),(cx2+54,40),"16 בורג תקרה נפרד"),((5,-.5),(cx2+54,top2-8),"17 דסקית עליונה"),((3,-10.6),(cx2+54,top2+36),"ראש הבורג"),((5.4,-8.7),(cx2+54,top2+22),"17 דסקית תחתונה"),((3,-5.5),(cx2+54,top2+8),"26 שרוול מרווח"),((17,-24.5),(cx2+54,top2+62),"סל בקצה המתלה")): px,py=Q(x,z); s.lead(px,py,tx,ty,t,3.4,"right",True)
    for (x,z),(tx,ty),t in (((-3.8,-4.4),(cx2-54,top2+6),"21 לולאה סביב הבורג"),((-5.8,-6.9),(cx2-54,top2+17),"11 סליל מסתובב"),((-13.5,-18.5),(cx2-54,top2+50),"21 כבל רפוי בסל"),((-1.6,-31),(cx2-54,top2+76),"קשר לעין הכדור")): px,py=Q(x,z); s.lead(px,py,tx,ty,t,3.4,"left",True)
    s.notes(14,186,214,"איך המנגנון עובד",["מנוע א׳ מסובב את הרוטור (3), ומנוע ב׳ מסובב את התוף (4). שניהם באותה מהירות: הכדור מסתובב במקום.","רק התוף מסתובב: שלושת החוטים נפרקים או נאספים, והכדור יורד או עולה.","מכסה הרוטור (2) תלוי בחרוט שבבסיס (1). זה המיסב שנושא את כל החלק המסתובב.","קשת על התוף פוגשת עמוד על המסגרת (5) בשני קצות המהלך. זה המעצור המכני."],3.5)
    s.notes(236,186,172,"כבל האבטחה",["הלולאה (21) מקיפה את הבורג עצמו, בין שתי דסקיות. סליל (11) שנשבר לא משחרר אותה.","בליטה במכסה הרוטור דוחפת את זרוע הסליל, ולכן הכבל מסתובב עם הכדור ולא נפתל.","אורך חופשי 248 מ״מ מהבורג עד עין הכדור: כ‑15 מ״מ רפיון כשהכדור למטה.","גומי דק (25) שזור לאורך הכבל ואוסף את הרפיון, כדי שלא ייתפס כשהמתלה נכנס לרוטור.","ניילון ולא Dyneema: ניילון נמתח ומרכך נפילה."],3.5)
    return s
if __name__=="__main__":
    import pickle; s=viewsheet3(); pickle.dump(s,open(BUILD+"sh3.pkl","wb")); pdf([s],BUILD+"s3.pdf")
