@echo off
TITLE EVE RADAR - MISSION CONTROL (SINGLE WINDOW)
COLOR 0B

:: Ana dizine (EVE_trader) odaklan
cd /d "%~dp0"

echo  __________________________________________
echo ^|                                          ^|
echo ^|     EVE RADAR - ALL-IN-ONE CONSOLE       ^|
echo ^|__________________________________________^|
echo.

:: 1. Backend'i arka planda (ayni pencerede) baslat
echo [1/2] Backend ateşleniyor...
:: /b parametresi sayesinde yeni pencere acmaz
start /b cmd /c "uvicorn main:app --host 0.0.0.0 --port 8000"

:: Backend'in ayaga kalkmasi icin 2 saniye bekle
timeout /t 2 /nobreak > nul

:: 2. Frontend klasorune git ve baslat
echo [2/2] Frontend (Vite) yukleniyor...
cd frontend

:: Frontend calisirken bu pencereyi mesgul edecegi icin 'start /b' yapmiyoruz
:: Boylece tum loglari burada goreceksin
echo [SYSTEM] Tum sistemler bu pencere üzerinden akacak.
echo [INFO] Tarayici 5 saniye icinde acilacak...

:: Tarayiciyi birazdan acilacak sekilde kuyruga at
start "" /b cmd /c "timeout /t 5 /nobreak > nul && start http://localhost:5173"

:: Simdi Vite'i baslat (Bu komut pencereyi kilitler ve loglari doker)
npm run dev

echo.
echo [DIKKAT] Eger buraya kadar geldiysen sistem durmus demektir.
pause