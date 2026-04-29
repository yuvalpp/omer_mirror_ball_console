@echo off
call C:\Espressif\idf_cmd_init.bat esp-idf-v5.3.1
cd /d "%~dp0"
call idf.py set-target esp32s3
call idf.py build
call idf.py -p COM3 flash
