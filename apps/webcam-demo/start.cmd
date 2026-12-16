@echo off
cd /d "%~dp0"
echo Nesne ogrenme uygulamasi baslatiliyor...
echo Tarayicida http://localhost:8766 adresini acin.
echo Bu pencereyi uygulamayi kullandiginiz surece acik tutun.
python eye_server.py
pause
