@echo off
title SPK MOORA - Pemilihan Smartphone Android Terbaik (Flask)
echo ===========================================================================
echo   SPK PEMILIHAN SMARTPHONE ANDROID TERBAIK (METODE MOORA)
echo   Universitas Trunojoyo Madura - Teknik Informatika (2026)
echo ===========================================================================
echo.
cd /d "%~dp0"

if not exist spk_moora.db (
    echo [INFO] Database spk_moora.db belum ditemukan. Menginisialisasi basis data...
    python init_db.py
    echo.
)

echo [INFO] Menjalankan server Flask lokal...
echo [INFO] Buka browser Anda di: http://127.0.0.1:5000
echo [INFO] Akun Login:
echo        - Admin : admin / admin123
echo        - Viewer: viewer / viewer123
echo.
echo Tekan Ctrl+C untuk menghentikan server.
echo ===========================================================================
python app.py
pause
