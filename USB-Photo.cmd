@echo off
"%USERPROFILE%\.platformio\penv\Scripts\python.exe" "%~dp0usb_photo.py"
if errorlevel 1 (pause) else (explorer.exe "%~dp0photos")
