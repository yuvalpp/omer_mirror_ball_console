#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdarg>
#include <cmath>
#include <string>
#include <algorithm>
#include <functional>
#include <initializer_list>
using std::min; using std::max;
#define PI 3.14159265358979
#define IRAM_ATTR
#define DRAM_ATTR
#define PROGMEM
#define OUTPUT 1
#define INPUT_PULLUP 2
#define HIGH 1
#define LOW 0
#define CHANGE 3
#define constrain(a,l,h) ((a)<(l)?(l):((a)>(h)?(h):(a)))
struct String:std::string{ using std::string::string; String(){} String(const std::string&s):std::string(s){} void trim(){while(size()&&isspace(back()))pop_back();} float toFloat()const{return atof(c_str());} };
inline String operator+(const char*a,const String&b){return String(std::string(a)+std::string(b));}
extern double T; extern int duty[40]; extern int lvl[40]; extern bool btn; extern void simRun(double);
inline uint32_t millis(){return uint32_t(T*1e3);} inline uint32_t micros(){return uint32_t(T*1e6);} inline void delay(int ms){simRun(ms*1e-3);}
inline void pinMode(int,int){} inline void digitalWrite(int p,int v){lvl[p]=v;} inline int digitalRead(int p){return p==0?!btn:lvl[p];}
inline void ledcAttach(int,int,int){} inline void ledcWrite(int p,int d){duty[p]=d;}
inline void attachInterrupt(int,void(*)(),int){} inline void noInterrupts(){} inline void interrupts(){}
struct SerialT{ std::string in; void begin(int){} int available(){return in.size();} char read(){char c=in[0];in.erase(0,1);return c;} void println(const std::string&s){printf("  [%.1fs] %s\n",T,s.c_str());} void printf_(const char*){} void printf(const char*f,...){va_list a;va_start(a,f);::printf("  [%.1fs] ",T);vprintf(f,a);va_end(a);} }; extern SerialT Serial;
