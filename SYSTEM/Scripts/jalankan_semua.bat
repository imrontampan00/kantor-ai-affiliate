@echo off
REM Menjalankan semua uji Tahap 1 dan Tahap 2 untuk Kantor AI Affiliate (Windows).
REM Cara pakai: klik dua kali file ini, atau jalankan dari Command Prompt.

cd /d "%~dp0\..\.."
set BASE=%CD%

echo === Tahap 1: membangun dan menguji struktur ===
py -3 "%~dp0buat_kantor.py" "%BASE%"
if errorlevel 1 goto gagal
py -3 "%~dp0uji_kantor.py" "%BASE%"
if errorlevel 1 goto gagal

echo.
echo === Tahap 2: komunikasi dan pengawasan SPV ===
py -3 "%~dp0komunikasi_spv.py" "%BASE%"
if errorlevel 1 goto gagal

echo.
echo === Tahap 3: manager dan pusat pengendali ===
py -3 "%~dp0uji_tahap3.py" "%BASE%"
if errorlevel 1 goto gagal

echo.
echo SEMUA UJI LULUS.
pause
exit /b 0

:gagal
echo.
echo ADA UJI YANG GAGAL. Periksa pesan di atas.
pause
exit /b 1
