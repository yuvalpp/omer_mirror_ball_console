#pragma once
#define WIFI_AP 1
struct IP{std::string toString(){return "192.168.4.1";}}; struct W{void mode(int){}void softAP(const char*,const char*){}IP softAPIP(){return{};}}; extern W WiFi;
