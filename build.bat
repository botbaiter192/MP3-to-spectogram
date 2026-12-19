@echo off
python -m pip install -r requirements.txt pyinstaller==6.22.3 || exit /b 1
python -m PyInstaller --onefile --console --noupx --icon NONE spectrogram.py
