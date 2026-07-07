@echo off
chcp 65001 >nul
title ضغط الصور - CBZ

echo ====================================
echo     ضغط الصور وتجميعها في CBZ
echo ====================================
echo.

:: تحقق من Python
python --version >nul 2>&1
if %errorlevel% equ 0 goto :run

:: Python غير موجود — جرّب التثبيت عبر winget
echo Python غير مثبت، جاري التثبيت التلقائي...
echo.
winget install -e --id Python.Python.3.11 --silent --accept-source-agreements --accept-package-agreements >nul 2>&1

:: تحقق مجدداً بعد التثبيت
python --version >nul 2>&1
if %errorlevel% equ 0 goto :run

:: فشل التثبيت — افتح صفحة التحميل
echo فشل التثبيت التلقائي.
echo سيُفتح موقع Python، ثبّته ثم شغّل هذا الملف مجدداً.
echo.
start https://www.python.org/downloads/
pause
exit /b 1

:run
echo Python موجود، جاري تشغيل البرنامج...
echo.
python compress.py
if %errorlevel% neq 0 pause
