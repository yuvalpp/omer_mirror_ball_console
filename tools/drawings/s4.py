from paths import *
from s1 import *; from s3 import HP
G={}
for p,i,q in A: G.setdefault(p,[]).append(q)
def pv(s,q,p,vw,cx,cy,k,lw=1.8,sec=None,ctr=None,hatch="hA"):
    "draw a part; (cx,cy) is the paper place of ctr (default: origin)"
    d,u,r=frame(vw); c=np.array(ctr if ctr is not None else (0,0,0),float)
    P=lambda *a:(cx+(np.array(a,float)-c)@r*k,cy-(np.array(a,float)-c)@u*k)
    qq=cut(q,sec) if sec is not None else q
    im,f,b=vt.render([item(p,0,qq)],vw,300/25.4*k,lw=lw); o=(c@r,c@u); s.img(im,cx+(b[0]-o[0])*k,cy-(b[3]-o[1])*k,(b[2]-b[0])*k,(b[3]-b[1])*k)
    if sec is not None:
        for F_ in secfaces(q,sec): s.raw(f'<path fill-rule="evenodd" fill="url(#{hatch})" stroke="#111" stroke-width=".35" d="'+"".join("M"+"L".join("%.2f,%.2f"%P(x,sec,z) for x,z in L)+"Z" for L in F_)+'"/>')
    return P
R=math.radians; ca=lambda a:math.cos(R(a)); sa=lambda a:math.sin(R(a))
def viewsheet4():
    s=Sheet("תבנית קידוח לתקרה","1:1",4,T); cx,cy=112,150; P=lambda x,y:(cx-x,cy-y)
    s.raw(f'<circle cx="{cx}" cy="{cy}" r="95.8" fill="none" stroke="#111" stroke-width=".35"/><circle cx="{cx}" cy="{cy}" r="98" fill="none" stroke="#888" stroke-width=".25" stroke-dasharray="3 1.5"/><circle cx="{cx}" cy="{cy}" r="84" fill="none" stroke="#1f6f77" stroke-width=".18" stroke-dasharray="6 1.2 1.2 1.2"/>')
    s.cl(cx-103,cy,cx+103,cy); s.cl(cx,cy-103,cx,cy+103)
    def h(x,y,t,sub):
        s.raw(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3" fill="none" stroke="#111" stroke-width=".4"/>'); s.line(x-6,y,x+6,y,.2); s.line(x,y-6,x,y+6,.2); s.text(x,y+11,t,4.2,w=700); s.text(x,y+15.5,sub,3)
    for a in(40,160,280): x,y=P(84*ca(a),84*sa(a)); s.line(cx,cy,x,y,.13,"#1f6f77","6 1.2 1.2 1.2"); h(x,y,"בורג בסיס","קדח 6 בבטון")
    h(cx,cy,"בורג כבל האבטחה","קדח 6 בבטון")
    x,y=P(98*ca(228),98*sa(228)); s.raw(f'<path d="M{x},{y} l-9,9" stroke="#c23b1e" stroke-width=".8"/><circle cx="{x}" cy="{y}" r="2" fill="#c23b1e"/>'); s.text(x-22,y+15,"יציאת כבל ההזנה",3.4,w=600,c="#c23b1e")
    s.text(cx,cy-60,"מבט מלמטה אל התקרה",4.4,w=600)
    s.dimh(cx-84,cx,cy-22,cy,cy,"R84") if False else None
    x,y=P(84*ca(160),84*sa(160)); s.text((cx+x)/2+4,(cy+y)/2-2,"R84",3.6,rot=math.degrees(math.atan2(y-cy,x-cx)) if x>cx else math.degrees(math.atan2(cy-y,cx-x)),bg=True,rtl=False)
    # 120 deg arc
    x1,y1=P(30*ca(40),30*sa(40)); x2,y2=P(30*ca(160),30*sa(160)); s.raw(f'<path d="M{x1},{y1} A30,30 0 0 1 {x2},{y2}" fill="none" stroke="#111" stroke-width=".2"/>'); s.text(cx,cy-32,"120°",3.6,bg=True,rtl=False)
    # scale check
    s.line(236,250,336,250,.4); [s.line(236+i*10,250,236+i*10,247 if i%5 else 245,.3) for i in range(11)]; s.text(286,243,"בדיקת קנה מידה: 100 מ״מ בדיוק",3.6)
    s.notes(232,20,176,"איך משתמשים",["הדפס ב‑A3, ‏100%, בלי 'התאם לעמוד'. מדוד את הסרגל שלמטה: חייב לצאת 100 מ״מ.","אין מדפסת A3? הצמד את הבסיס המודפס (1) לתקרה, הכנס למרכזו את מדריך הקידוח המודפס, וסמן דרך החורים.","סמן ארבע נקודות: שלוש ברדיוס 84 מ״מ ואחת במרכז.","בטון: קדח בקוטר 6 ובעומק 35 מ״מ, והכנס דיבל 6×30. עץ: קדח מוביל בקוטר 2.5 מ״מ.","תקרת גבס או תקרה אקוסטית: לא לקבע ללוח עצמו. צריך לוח עץ או קורה מאחור, או עוגן שמתאים לעומס.","סובב את התבנית כך שיציאת כבל ההזנה תפנה לשקע.","בדוק לפני הקידוח שאין חשמל או צנרת בנקודות."],3.7)
    s.notes(232,140,176,"הבורג המרכזי",["סדר מלמעלה למטה: דסקית, סליל (11) עם השרוול (26) בתוכו, דסקית, ראש הבורג.","הכבל קשור בלולאה סביב הסליל לפני ההברגה.","הדק עד הסוף: השרוול שומר על המרווח, והסליל נשאר חופשי להסתובב."],3.7)
    s.dimh(cx-95.8,cx+95.8,cy+118,cy,cy,"Ø191.6"); s.text(cx,cy-106,"קו מקווקו: מעטפת Ø196",3.4,c="#555")
    return s
def viewsheet5():
    s=Sheet("בסיס (1)","1:1",5,T); q=G["Base"][0]
    P=pv(s,q,"Base","bottom",112,128,1); s.cl(8.5,128,215,128); s.cl(112,26,112,230)
    s.dimh(112-95.8,112+95.8,236,128,128,"Ø191.6")
    for a,t in((40,"3×Ø4.6, R84"),): 
        x,y=P(84*ca(a),84*sa(a),0); s.lead(x,y,14,34,t,3.4,"right")
    x,y=P(67*ca(-50),67*sa(-50),0); s.lead(x-3,y+4,22,218,"שקע מנוע א׳: 10.4×12.4, R67, ‏‎-50°",3.4,"right",True)
    x,y=P(67*ca(130),67*sa(130),0); s.lead(x+3,y-4,168,22,"שקע מנוע ב׳: 130°",3.4,"right",True)
    x,y=P(82*ca(200),82*sa(200),0); s.lead(x,y+10,206,210,"חריץ בקר 52.6×1.9",3.4,"left",True)
    s.lead(*P(86*ca(238),86*sa(238),-11),216,226,"עיגון כבל ההזנה: קשירה בחוט (20)",3.4,"right",True)
    s.lead(*P(66*ca(272),66*sa(272),-13),70,240,"8 תפסני חוטים, R67.2",3.4,"right",True)
    P=pv(s,q,"Base","front",312,46,.86,sec=0.0); X=lambda x,z:P(x,0,z)
    s.text(312,28,"חתך דרך הציר, ‏1:1.16",4.2,w=600); s.cl(312,34,312,100)
    (x1,yt),(x2,_)=X(-31.5,0),X(31.5,0); s.dimh(x1,x2,38,yt,yt,"Ø63"); (x1,y),(x2,_)=X(-26,-7.5),X(26,-7.5); s.dimh(x1,x2,62,y,y,"Ø52")
    (_,y1),(_,y2)=X(0,0),X(0,-43); s.dimv(y1,y2,224,X(-95,0)[0],X(-75,0)[0],"43"); (_,y3)=X(0,-7.5); s.dimv(y1,y3,398,X(37,0)[0],X(34,0)[0],"7.5")
    x,y=X(29,-4.6); s.lead(x,y,346,78,"חרוט 45°: מושב המיסב",3.4,"right",True)
    s.notes(226,112,182,"בדיקה אחרי הדפסה",["מכסה הרוטור (2) יושב בחרוט ומסתובב ביד בלי נענוע. חספוס: שיוף קל בנייר 400.","מנוע N20 נכנס לשקע ביד, בלי כוח. שקע הדוק: שייף. אל תדפוק.","לוח הבקר מחליק בחריץ. לוח באורך אחר: שנה את esp_length במודל והדפס שוב.","חורי M3 בקוטר 2.6 מ״מ: הבורג חותך לעצמו תבריג. עצור כשהראש נוגע.","רפידות התקרה בעובי 8.5 מ״מ, בלי סדקים בין השכבות."],3.7)
    s.notes(226,176,182,"הדפסה",["הצד של התקרה על המשטח. בלי תמיכות.","5 קירות, מילוי 50%, שכבה 0.2 מ״מ."],3.7)
    return s
if __name__=="__main__":
    import pickle
    for n,f in((4,viewsheet4),(5,viewsheet5)): s=f(); pickle.dump(s,open(BUILD+f"sh{n}.pkl","wb")); pdf([s],BUILD+f"s{n}.pdf")
