#pragma once
struct Preferences{void begin(const char*){}bool getBool(const char*,bool d){return d;}float getFloat(const char*,float d){return d;}void putBool(const char*,bool){}void putFloat(const char*,float){}};
