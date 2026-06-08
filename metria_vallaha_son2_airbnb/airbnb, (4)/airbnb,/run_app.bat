@echo off
cd /d "%~dp0"
echo "Setting up environment..."
if not exist .venv2 (
    python -m venv .venv2
)
call .venv2\Scripts\activate.bat
echo "Installing requirements..."
pip install -r requirements.txt
echo "Starting Streamlit..."
streamlit run app\streamlit_app.py
