@echo off
cd /d %~dp0
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Starting Song Detection App...
echo Open your browser to http://localhost:5000
echo.
python app.py

pause
