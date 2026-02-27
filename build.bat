@echo off
echo Building Sync or Swim...
pyinstaller --onefile --windowed --name "SyncOrSwim" ^
    --add-data "assets;assets" ^
    run.py
echo Done! Check the dist/ folder for SyncOrSwim.exe
pause
