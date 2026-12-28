#pragma once
#define HTTP_GET 0
#define HTTP_POST 1
struct WebServer{WebServer(int){}void on(const char*,int,std::function<void()>){}void send(int,const char*,const char*){}void send_P(int,const char*,const char*){}void begin(){}void handleClient(){}String arg(const char*){return "2";}};
