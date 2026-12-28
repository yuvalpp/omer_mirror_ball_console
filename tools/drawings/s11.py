from paths import *
from s10 import *
from s4 import ca,sa
def viewsheet_route():
    s=Sheet("מסלול החוטים בבסיס","1.15:1",11,T); k=1.15; cx,cy=122,142
    its=[]
    for p,i,q in A:
        if p in("Base","Gear motor N20 with encoder","ESP32 board","Motor driver") or (p=="Screw M3" and i in(20,21)):
            it=item(p,i,q); it["color"]=tuple(.6*c+.4 for c in it["color"]) if p=="Base" else it["color"]; its.append(it)
    im,f,b=vt.render(its,"bottom",300/25.4*k,lw=1.7); s.img(im,cx+b[0]*k,cy-b[3]*k,(b[2]-b[0])*k,(b[3]-b[1])*k)
    P=lambda r,a:(cx-r*ca(a)*k,cy-r*sa(a)*k)
    def path(pts,c,w=1.5,dash=None):
        q=[]
        for (r1,a1),(r2,a2) in zip(pts,pts[1:]):
            n=max(2,int(abs(a2-a1)/2)+2) if abs(r1-r2)<9 else 2
            q+=[P(r1+(r2-r1)*t/(n-1),a1+(a2-a1)*t/(n-1)) for t in range(n)]
        s.raw(f'<polyline points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in q)}" fill="none" stroke="#fff" stroke-width="{w+.9}" stroke-linecap="round" stroke-linejoin="round" opacity=".85"/><polyline points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in q)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {f"""stroke-dasharray="{dash}" """ if dash else ""}/>')
    MA,MB,PW,OP="#1f5fbf","#7a3fb0","#cf2a1e","#e07b00"
    path([(67,130),(70,140),(67.2,147),(67.2,191),(68,197)],MB,2.1); path([(67.2,191),(74,196)],MB,1.2)
    path([(67,-50),(70,-61),(67.2,-66),(67.2,-146),(68,-152)],MA,2.1); path([(67.2,-146),(75,-150)],MA,1.2)
    path([(108,228),(98,228),(91,234),(83,240),(75,226),(70,211)],PW,2.0); path([(75,222),(80,214)],PW,1.2)
    for (r,a) in ((86,238),): x,y=P(r,a); s.raw(f'<circle cx="{x}" cy="{y}" r="3.4" fill="none" stroke="#c23b1e" stroke-width=".9"/>')
    lab=lambda r,a,tx,ty,t,sd: s.lead(*P(r,a),tx,ty,t,3.7,sd,True,600)
    lab(67.2,-105,150,22,"א: מנוע א׳, 6 חוטים, 230 מ״מ","right") if False else None
    x,y=P(67.2,-100); s.lead(x,y,40,272,"א׳ (כחול): מנוע א׳, 6 חוטים, 230 מ״מ",3.7,"right",True,600)
    x,y=P(67.2,170); s.lead(x,y,214,60,"ב׳ (סגול): מנוע ב׳, 6 חוטים, 200 מ״מ",3.7,"right",True,600)
    x,y=P(104,228); s.lead(x,y,226,236,"הזנה 5V (אדום), מהשקע",3.7,"right",True,600)
    x,y=P(86,238); s.lead(x,y,200,254,"קשירה בחוט (20): מונעת תלישה של כבל ההזנה",3.4,"right",True)
    x,y=P(70,254); s.lead(x,y,16,254,"8 תפסנים מודפסים מחזיקים את החוטים",3.4,"right",True)
    x,y=P(68,203); s.lead(x,y,146,146,"14 דרייבר, קשור בחוט",3.4,"left",True)
    # channel section 3:1
    gx,gy,g=300,96,3.2; s.text(gx,80,"חתך בתפסן, ‏3:1",4.2,w=600); Z=lambda r,z:(gx+(r-67.2)*g,gy-(z+4)*g)
    poly=lambda pts,c="url(#hA)": s.raw(f'<polygon points="{" ".join("%.2f,%.2f"%Z(*p) for p in pts)}" fill="{c}" stroke="#111" stroke-width=".4"/>')
    poly([(56,0),(80,0),(80,-4),(56,-4)]); poly([(61.8,-4),(63.2,-4),(63.2,-9),(66,-11.8),(66,-13.8),(61.8,-9.6)],"url(#hB)"); poly([(72.6,-4),(71.2,-4),(71.2,-9),(68.4,-11.8),(68.4,-13.8),(72.6,-9.6)],"url(#hB)"); poly([(56,-8.2),(58,-8.2),(58,-14.2),(56,-14.2)],"#bfe0e2")
    for i,(r,z) in enumerate(((64.4,-5),(66.2,-5),(68,-5),(69.8,-5),(65.3,-6.7),(67.1,-6.7),(68.9,-6.7))): x,y=Z(r,z); s.raw(f'<circle cx="{x}" cy="{y}" r="{.75*g}" fill="{[MA,PW,"#222","#c99700","#2b8a3e",MA,"#d6409f"][i]}" stroke="#111" stroke-width=".2"/>')
    x1,y=Z(66,-13.8); x2,_=Z(68.4,-13.8); s.dimh(x1,x2,y+7,y,y,"2.4"); x,y=Z(58,-11); s.lead(x,y,259,104,"שיני הרוטור",3.3,"left",True); x,y=Z(62.4,-8); s.lead(x,y,262,138,"הדופן חוצצת: 3.8 מ״מ מהשיניים",3.3,"right",True)
    s.table(248,158,160,[("קו","חוטים","עובי","אורך לחיתוך"),("מנוע א׳","M1, M2, VCC, GND, C1, C2","26AWG","230 מ״מ"),("מנוע ב׳","M1, M2, VCC, GND, C1, C2","26AWG","200 מ״מ"),("בקר לדרייבר","IN1–IN4, EEP, GND","26AWG","90 מ״מ"),("5V לדרייבר ולבקר","V+, V-","22AWG","100 מ״מ"),("קבל 470µF","על VM ו‑GND של הדרייבר","–","רגליים קצרות")],[36,62,24,34],3.4)
    s.notes(248,196,160,"כללים",["כל החוטים נלחצים לתוך התפסנים. שום חוט לא חוצה את המרכז או עובר מתחת לתוף.","מגדל מנוע: החוטים עולים בצד הרחוק מהגלגל, קשורים פעם אחת סביב המגדל בחוט (20), בין 21 ל‑33 מ״מ מתחת לתקרה.","הדק את החוטים בין תפסן לתפסן: חוט רפוי יכול להגיע לשיניים.","השאר לולאת שירות של 3 ס״מ ליד הבקר, ובודד כל הלחמה בשרוול.","לפני סגירה: סובב את הרוטור ביד סיבוב שלם וודא שאין מגע בחוט."],3.5)
    return s
if __name__=="__main__":
    pdf([viewsheet_route()],BUILD+"s11r.pdf")
