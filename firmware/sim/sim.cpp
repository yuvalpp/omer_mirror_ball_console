#include "Arduino.h"
double T=0; int duty[40]; int lvl[40]; bool btn=false; SerialT Serial;
#include "WiFi.h"
W WiFi;
#include "../orbit/orbit.ino"
// plant: two geared motors with lag, unequal strength, stiction, ball weight and the printed stops
double a=17,b=17+130,va=0,vb=0,KA=1.0,KB=.93,jam=-1; bool swapEncB=false,swapB=false; long qa=0,qb=0; double peakPush=0;
void quad(int p1,int p2,long q){static const int s[4]={0,2,3,1}; int g=s[((q%4)+4)%4]; lvl[p1]=g>>1; lvl[p2]=g&1;}
void plant(double dt){
  bool on=lvl[PIN_SLEEP]; auto eff=[&](int p1,int p2){return (duty[p1]-duty[p2])/1023.0;};
  double ua=on?eff(PIN_A1,PIN_A2):0, ub=on?eff(PIN_B1,PIN_B2):0; if(swapB)ub=-ub;
  double vfree=62; // deg/s of the big gear at 5 V
  double ta=ua*vfree*KA, tb=ub*vfree*KB+2.5; // weight helps the drum pay out
  auto st=[&](double u,double v,double t){return fabs(u)<.06&&fabs(v)<.5?0.0:t;};
  ta=st(ua,va,ta-(ua>0?1:-1)*3.5); tb=st(ub,vb,tb-(ub>0?1:-1)*3.5);
  va+=(ta-va)*dt/.05; vb+=(tb-vb)*dt/.05; if(!on){va=vb=0;}
  a+=va*dt; b+=vb*dt; double l=b-a; if(l<0){b=a; vb=va; peakPush=std::max(peakPush,fabs(ub));} if(l>290){b=a+290;vb=va;} if(jam>=0&&l<jam&&vb<va){b=a+jam;vb=va;}
  long na=lround(a*CNT_PER_DEG), nb=lround(b*CNT_PER_DEG); while(qa!=na){qa+=na>qa?1:-1;quad(PIN_EA1,PIN_EA2,qa);isrA();} while(qb!=nb){qb+=nb>qb?1:-1; long q=swapEncB?-qb:qb; quad(PIN_EB1,PIN_EB2,q);isrB();}
}
void simRun(double s){double e=T+s; while(T<e){T+=1e-4;plant(1e-4);}}
double lo=1e9,hi=-1e9; void runLoop(double s,bool rec=false){double e=T+s; while(T<e){simRun(1e-3); loop(); if(rec){lo=std::min(lo,b-a);hi=std::max(hi,b-a);}}}
int until(State s,double lim){double t0=T; while(state!=s&&T-t0<lim)runLoop(.01); return state==s;}
#define CHECK(c,...) {printf("%s ",(c)?"PASS":"FAIL");printf(__VA_ARGS__);printf("\n"); if(!(c))bad++;}
int main(int c,char**v){int bad=0; int k=atoi(v[1]);
  if(k==1)swapEncB=true; if(k==2)swapB=true;
  qa=lround(a*CNT_PER_DEG);qb=lround(b*CNT_PER_DEG);quad(PIN_EA1,PIN_EA2,qa);quad(PIN_EB1,PIN_EB2,swapEncB?-qb:qb);
  setup(); runLoop(.2); CHECK(state==S_BOOT,"waits for a person on the first run");
  if(k==0){
   Serial.in="ta\n"; runLoop(.1); runLoop(.5); Serial.in="tb\n"; runLoop(.1); runLoop(.5);
   double t0=T; Serial.in="home\n"; runLoop(.1); CHECK(until(S_DOCKED,60),"homing found the top in %.1f s, push at the stop %.0f%% of full",T-t0,peakPush*100); runLoop(2); CHECK(fabs((b-a)-1.5)<.6,"docked at %.2f deg",b-a);
   { double a1=a; Serial.in="one\n"; lo=1e9;hi=-1e9; runLoop(30,true); CHECK(fabs(a-a1-360)<1&&state==S_DOCKED&&hi-lo<2,"one test turn: %.1f deg, height moved %.2f mm",a-a1,(hi-lo)*MM_PER_DEG); lo=1e9;hi=-1e9; }
   t0=T; cmdDown(); CHECK(until(S_PARTY,40),"went down in %.1f s, real lift %.1f deg = %.0f mm",T-t0,b-a,(b-a)*MM_PER_DEG);
   runLoop(6); double a0=a; runLoop(600,true); CHECK(hi-lo<2,"10 minutes of turning: %.1f turns, height moved %.2f mm in all",(a-a0)/360,(hi-lo)*MM_PER_DEG);
   cmdSpin(-4); runLoop(120); CHECK(state==S_PARTY&&fabs(va+24)<1.5,"fast the other way: %.1f deg/s",va);
   t0=T; cmdUp(); CHECK(until(S_DOCKED,60),"went up in %.1f s with settling, lift %.2f deg",T-t0,b-a);
   cmdDown(); runLoop(4); cmdStop(); double l=b-a; runLoop(1); CHECK(state==S_STOPPED,"stop: moved %.1f mm more",((b-a)-l)*MM_PER_DEG);
   cmdUp(); CHECK(until(S_DOCKED,40),"up again after stop, lift %.2f",b-a);
   cmdDown(); until(S_PARTY,40); jam=100; cmdUp(); CHECK(until(S_FAULT,60),"blocked on the way up: %s, at %.0f deg",faultText.c_str(),b-a); 
   jam=-1; Serial.in="home\n"; runLoop(.1); CHECK(until(S_DOCKED,60),"recovers after a fault, lift %.2f",b-a);
   cmdDown(); runLoop(3); cmdUp(); CHECK(until(S_DOCKED,60),"turned back half way, lift %.2f",b-a);
  } else { Serial.in="home\n"; runLoop(.1); CHECK(until(S_FAULT,60),"wrong direction caught: %s (real lift %.0f deg)",faultText.c_str(),b-a); }
  printf(bad?"%d FAILED\n":"all passed\n",bad); return bad; }
