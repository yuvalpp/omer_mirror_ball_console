from paths import *
from s2 import *
def box(s,x,y,w,h,t,sub,c): s.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{c}" stroke="#111" stroke-width=".45"/>'); s.text(x+w/2,y+7,t,4.4,w=700); s.text(x+w/2,y+12.4,sub,3,c="#333")
def pin(s,x,y,t,side): s.raw(f'<circle cx="{x}" cy="{y}" r="1.1" fill="#fff" stroke="#111" stroke-width=".4"/>'); s.text(x+(3 if side=="r" else -3),y+1.2,t,3.3,"left" if side=="r" else "right",rtl=False,w=600)
def wire(s,pts,c,w=.7): s.raw(f'<polyline points="{" ".join(f"{a},{b}" for a,b in pts)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>')
RED,BLK,YEL,GRN,BLU,ORG,PUR="#cf2a1e","#222","#c99700","#2b8a3e","#1f5fbf","#e07b00","#7a3fb0"
def viewsheet10():
    s=Sheet("תרשים חיווט","ללא",10,T)
    box(s,20,40,52,34,"ספק USB (22)","בשקע, מחוץ למכשיר","#f1f4f5"); box(s,120,24,74,150,"ESP32 DevKit (13)","30 פינים","#dff0e6"); box(s,232,60,60,96,"DRV8833 (14)","דרייבר כפול","#f3dfe2"); box(s,334,24,66,70,"מנוע א׳ (12)","סיבוב הרוטור","#eef1f3"); box(s,334,118,66,70,"מנוע ב׳ (12)","הרמה והורדה","#eef1f3")
    L={"5V":(120,46),"GND":(120,56)}
    # left power
    pin(s,72,56,"+5V","l"); pin(s,72,66,"GND","l"); pin(s,120,56,"5V (VIN)","r"); pin(s,120,66,"GND","r")
    wire(s,[(72,56),(120,56)],RED,1.1); wire(s,[(72,66),(120,66)],BLK,1.1)
    s.text(96,50,"כבל 5V (23), מעוגן בבסיס",3.2)
    # rail down and across to driver
    yv,yg=186,194; wire(s,[(92,56),(92,yv),(222,yv),(222,76),(232,76)],RED,1.1); wire(s,[(84,66),(84,yg),(227,yg),(227,86),(232,86)],BLK,1.1)
    for x,y,c in((92,56,RED),(84,66,BLK)): s.raw(f'<circle cx="{x}" cy="{y}" r="1.4" fill="{c}"/>')
    # capacitor
    cx=206; wire(s,[(cx,yv),(cx,yv+2.6)],RED,1.1); s.raw(f'<circle cx="{cx}" cy="{yv}" r="1.4" fill="{RED}"/><circle cx="{cx}" cy="{yg}" r="1.4" fill="{BLK}"/>'); s.line(cx-5,yv+2.8,cx+5,yv+2.8,.8); s.line(cx-5,yv+5,cx+5,yv+5,.8); wire(s,[(cx,yv+5),(cx,yg)],BLK,1.1); s.text(cx-7,yv+5.2,"+",3.4,rtl=False,w=700); s.text(cx,yg+6,"קבל 470µF (24), צמוד לדרייבר",3.4)
    pin(s,232,76,"VCC (VM)","r"); pin(s,232,86,"GND","r")
    sig=[("GPIO 25","IN1",104,104),("GPIO 26","IN2",112,112),("GPIO 27","IN3",120,120),("GPIO 13","IN4",128,128),("GPIO 33","EEP",138,138)]
    for i,(a,b,y1,y2) in enumerate(sig):
        pin(s,194,y1,a,"l"); pin(s,232,y2,b,"r"); xm=198+i*4.4; wire(s,[(194,y1),(xm,y1),(xm,y2),(232,y2)],[BLU,BLU,PUR,PUR,ORG][i],.7)
    # driver outputs
    for (lab,y,ty,c) in (("OUT1",80,44,BLU),("OUT2",88,52,BLU),("OUT3",112,138,PUR),("OUT4",120,146,PUR)):
        pin(s,292,y,lab,"l"); xm={"OUT1":300,"OUT2":304,"OUT3":304,"OUT4":300}[lab]; wire(s,[(292,y),(xm,y),(xm,ty),(334,ty)],c,.9)
    for y0,A_ in((44,True),(138,False)):
        for j,(t,c) in enumerate((("M1",None),("M2",None),("VCC 3.3V",RED),("GND",BLK),("C1",YEL),("C2",GRN))): pin(s,334,y0+j*8,t,"r")
    # encoder lines routed at the top / bottom
    pin(s,194,40,"3V3","l"); pin(s,194,48,"GPIO 18","l"); pin(s,194,56,"GPIO 19","l"); pin(s,194,150,"GPIO 21","l"); pin(s,194,158,"GPIO 22","l"); pin(s,194,166,"GND","l")
    wire(s,[(194,48),(308,48),(308,76),(334,76)],YEL); wire(s,[(194,56),(212,56),(212,52),(312,52),(312,84),(334,84)],GRN) 
    PK="#d6409f"; wire(s,[(194,40),(316,40),(316,60),(334,60)],PK); wire(s,[(316,60),(316,154),(334,154)],PK); s.raw(f'<circle cx="316" cy="60" r="1.2" fill="{PK}"/>')
    wire(s,[(194,166),(320,166),(320,68),(334,68)],BLK); wire(s,[(320,162),(334,162)],BLK); s.raw(f'<circle cx="320" cy="162" r="1.2" fill="{BLK}"/>')
    wire(s,[(194,150),(214,150),(214,170),(326,170),(334,170)],YEL); wire(s,[(194,158),(210,158),(210,178),(334,178)],GRN)
    s.table(20,206,230,[("אות","ESP32","אל","הערה"),("סיבוב","GPIO 25, 26","IN1, IN2","מנוע א׳"),("הרמה","GPIO 27, 13","IN3, IN4","מנוע ב׳"),("הפעלת דרייבר","GPIO 33","EEP (nSLEEP)","נמוך = מנועים כבויים"),("אנקודר א׳","GPIO 18, 19","C1, C2","הזנת אנקודר 3.3V בלבד"),("אנקודר ב׳","GPIO 21, 22","C1, C2","הזנת אנקודר 3.3V בלבד")],[40,46,46,90],3.6)
    s.notes(262,200,146,"חובה",["האנקודרים מקבלים 3V3 ולא 5V: פיני ה‑ESP32 לא עומדים ב‑5V.","לעולם לא לחבר USB למחשב וספק 5V יחד. לפני צריבה: נתק את הספק.","צבעי חוטי המנוע משתנים בין יצרנים. עקוב אחרי הסימון על לוח המנוע.","ULT בדרייבר נשאר לא מחובר.","מנוע מסתובב הפוך? שנה בקוד. אל תלחים מחדש.","אופציה: ספק 5V אטום (א1) מחליף את 22 ו‑23. הוא יושב בקופסה סגורה בתקרה (א2), וחשמלאי מחבר את ה‑230V. רק 5V מגיע למכשיר. לא לחבר שני ספקים יחד."],3.4)
    return s
EL=("ESP32 board","Motor driver"); RO=("Rotor","Drum","Pulley frame","Pulley","Rotor cap","Motor gear"); CO=("Ceiling screw","Washer M4","Cord spool","Cord sleeve"); MO="Gear motor N20 with encoder"
STEP=[("1. בקר ודרייבר",("Base",)+EL,"isob"),("2. תוף על הרוטור",("Rotor","Drum"),"isob"),("3. מסגרת וגלגלות",("Rotor","Drum","Pulley frame","Pulley"),"isob"),("4. גלגלים, מכסה ורוטור",("Base",)+EL+RO,"iso"),("5. מנועים",("Base",MO)+EL+RO,"isob"),("6. מתלה על שלושה חוטים",("Base",MO,"Hanger")+EL+RO,"isob"),("7. כבל אבטחה ותקרה",("Base",MO,"Hanger")+EL+RO+CO,"isob"),("8. מעטפת ואז כדור",None,"isob")]
P3=list(range(0,3)); F6=list(range(10,16)); C6=list(range(4,10)); M4_=list(range(16,20)); B2=[20,21]
SCR={1:B2,3:P3+F6,4:P3+C6+F6+B2,5:P3+F6+M4_+B2,6:P3+F6+M4_+B2,7:P3+F6+M4_+B2,8:list(range(0,25))}
def stepimg(n,px=1500):
    t,ps,vw=STEP[n-1]; NEW={1:EL,2:("Drum",),3:("Pulley frame","Pulley"),4:("Rotor cap","Motor gear"),5:(MO,),6:("Hanger",),7:CO,8:("Shell","Mirror ball","Cross pin")}[n]
    src=B if n in(6,7,8) else A; its=[]; vt.extra_lines[:]=[]
    vw={"iso":(V(-.964,-1.376,1.0),None),"isob":(V(-.964,-1.376,-.95),None)}[vw]
    for p,i,q in src:
        if ps is not None and p not in ps and not (p=="Screw M3" and i in SCR.get(n,())): continue
        o=(0,0,0); c=q.Center().toTuple(); r=math.hypot(*c[:2]) or 1
        if n==1 and p=="ESP32 board": o=(0,0,-30)
        if n==1 and p=="Motor driver": o=(0,0,-14)
        if n==1 and p=="Screw M3": o=(c[0]/r*22,c[1]/r*22,0)
        if n==2 and p=="Drum": o=(0,0,-34)
        if n==3 and p in("Pulley frame","Pulley"): o=(0,0,-26)
        if n==3 and p=="Screw M3": o=(0,0,-26) if i<3 else (0,0,-46)
        if n==4 and p in("Rotor","Drum","Pulley frame","Pulley"): o=(0,0,-60)
        if n==4 and p=="Screw M3" and (i<3 or i in F6): o=(0,0,-60)
        if n==4 and p=="Rotor cap": o=(0,0,34)
        if n==4 and p=="Screw M3" and i in C6: o=(0,0,62)
        if n==4 and p=="Motor gear": o=(-c[0]/r*20,-c[1]/r*20,-24)
        if n==5 and p==MO: o=(0,0,-36)
        if n==5 and p=="Screw M3" and i in M4_: o=(c[0]/r*18,c[1]/r*18,0)
        if n==7 and p in("Ceiling screw","Washer M4") and i<3: o=(0,0,-46)
        if n==7 and p in CO and not (p in("Ceiling screw","Washer M4") and i<3): o=(0,0,74)
        if n==8 and p=="Shell": o=(0,0,-45)
        if n==8 and p=="Screw M3" and i>=22: o=(c[0]/r*30,c[1]/r*30,-45)
        if n==8 and p in("Hanger","Mirror ball","Cross pin") : o=(0,0,-20)
        if n==8 and p=="Mirror ball": o=(0,0,-75)
        if n==8 and p=="Cross pin": o=(48,0,-20)
        if n==8 and p=="Screw M3" and i==3: o=(0,0,12)
        it=item(p,i,q,off=o)
        if p not in NEW: it["color"]=tuple(.55*c+.45*.93 for c in it["color"])
        else: it["color"]=(.93,.52,.22) if n!=8 or p!="Mirror ball" else it["color"]
        its.append(it)
    if n in(6,8): 
        dz=0 if n==6 else -20; vt.extra_lines[:]=[(l,(.1,.1,.1),2.6) for l in liftlines(-247+dz)]
    if n==7: vt.extra_lines[:]=[(l,(.1,.1,.1),2.6) for l in liftlines(-247)]+[([(0,0,66),(0,0,-214)],(.8,.22,.1),4)]
    im,f,b=vt.render(its,vw,6,lw=2.0); vt.extra_lines[:]=[]; return im,t
def viewsheet11():
    s=Sheet("סדר הרכבה","ללא",12,T)
    sub=["לוח בחריץ, 2 ברגים. דרייבר מבודד, קשור בחוט","קשור 3 חוטים בתוף, גריז, החלק על השרוול","3 גלגלות על ברגים, מסגרת ב‑6 ברגים","2 גלגלים חופשיים בחלונות, מכסה, רוטור, 6 ברגים","מנוע מלמטה דרך הגלגל, 2 ברגים לכל מנוע","חוט לכל זרוע, איזון, ואז בדיקה על השולחן","בורג מרכזי עם סליל, שרוול וכבל, ואז 3 ברגי בסיס","מעטפת, כבל לעין, פין ובורג נעילה, כדור"]
    for n in range(1,9):
        im,t=stepimg(n); bg=Image.new("RGB",im.size,"white"); bg.paste(im,(0,0),im); bg.save(BUILD+f"step{n}.png")
        c=(n-1)%4; r=(n-1)//4; x=412-(c+1)*101+0; y=12+r*126; w,h=97,100; k=min(w/im.width,h/im.height); s.img(im.resize((int(im.width*min(1,k*11.8)),int(im.height*min(1,k*11.8)))),x+(w-im.width*k)/2,y+10+(h-im.height*k)/2,im.width*k,im.height*k)
        s.text(x+w-1,y+6,t,4.6,"right",w=700); s.text(x+w-1,y+114,sub[n-1],3.35,"right")
        if c: s.line(x+w+2,y,x+w+2,y+118,.15,"#999")
    return s
from PIL import Image
if __name__=="__main__":
    import pickle
    for n,f in((10,viewsheet10),(11,viewsheet11)): s=f(); pickle.dump(s,open(BUILD+f"sh{n}.pkl","wb")); pdf([s],BUILD+f"s{n}.pdf")
