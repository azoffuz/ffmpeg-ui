@echo off
title AZOFFUZ FFMPEG UI Loading...
color 0b
echo.
echo ========================================================
echo           AZOFFUZ FFMPEG UI ISHGA TUSHMOQDA...
echo ========================================================
echo.
echo [INFO] Kerakli kutubxonalar tekshirilmoqda...
pip install -r requirements.txt >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARNING] Kutubxonalarni o'rnatishda xatolik bo'lishi mumkin.
) else (
    echo [OK] Kutubxonalar tayyor.
)

echo.
echo [INFO] Dastur ochilmoqda...
start /B pythonw main.py
echo.
echo [SUCCESS] Dastur fon rejimida ishga tushdi!
timeout /t 3 >nul
exit
