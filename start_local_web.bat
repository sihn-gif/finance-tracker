@echo off
chcp 65001 >nul
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo [1/3] Dang tao moi truong ao Python (venv)...
    where python >nul 2>&1
    if %errorlevel%==0 (
        python -m venv venv
    ) else (
        py -3 -m venv venv
    )
    if not exist "venv\Scripts\python.exe" (
        echo [LOI] Khong tim thay Python. Hay cai Python 3.11+ roi thu lai.
        pause
        exit /b 1
    )
    echo [2/3] Dang cai dat thu vien tu requirements.txt...
    .\venv\Scripts\python.exe -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [LOI] Cai dat thu vien that bai.
        pause
        exit /b 1
    )
)

if not exist "instance\finance.db" (
    echo [3/3] Lan dau chay: dang tao database va tai khoan mau (demo1 / 1234)...
    .\venv\Scripts\python.exe create_demo_year.py
)

echo Dang mo So chi tieu tai http://127.0.0.1:5000 ...
start "" "http://127.0.0.1:5000"
.\venv\Scripts\python.exe run.py
