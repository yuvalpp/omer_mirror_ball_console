@echo off
echo Copying project to C:\ESP32-Projects\dmx_test_sw to avoid long path issues...
xcopy /E /I /Y "c:\Users\YuvalPeleg\XEYE (Levitection)\xeyeDevDocs - Documents\Hardware\SW tool\ESP_light _control\dmx_test_sw" "C:\ESP32-Projects\dmx_test_sw"
echo.
echo Changing directory...
cd /D "C:\ESP32-Projects\dmx_test_sw"
echo.
echo Exporting ESP-IDF environment...
call C:\esp\v5.5.2\esp-idf\export.bat
echo.
echo Cleaning and Building...
call idf.py fullclean
call idf.py build flash -p COM3
echo Done.
