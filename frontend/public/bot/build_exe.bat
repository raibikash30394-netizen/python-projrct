@echo off
cd /d "%~dp0"
python -m pip install -U "selenium>=4.11" openpyxl requests keyboard flask beautifulsoup4 pyinstaller
python -m PyInstaller --onefile --name main main.py
copy /Y dist\main.exe main.exe
echo.
echo Naya main.exe ban gaya hai is folder mein. Ab main.exe chalao.
pause
