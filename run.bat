@echo off
cd /d "%~dp0"
echo Launching NutriBot Streamlit app...
start http://localhost:8501
".venv\Scripts\python.exe" -m streamlit run app.py --server.port 8501
pause
