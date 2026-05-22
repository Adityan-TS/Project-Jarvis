@echo off
echo Starting Ollama Service...
start "Ollama Service" /min "C:\Users\USER\AppData\Local\Programs\Ollama\ollama.exe" serve

timeout /t 5 /nobreak >nul

echo Starting Jarvis...
python main.py

pause