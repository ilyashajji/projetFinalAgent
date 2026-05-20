@echo off
echo ====================================================
echo 🏥 Demarrage du Systeme Multi-Agents Medical
echo ====================================================

echo [1/3] Demarrage du serveur MCP (Base de donnees locale)...
start "Serveur MCP" cmd /k "call .venv\Scripts\activate.bat && python mcp_server/server.py"

echo [2/3] Demarrage de l'API FastAPI (Backend)...
start "FastAPI Backend" cmd /k "call .venv\Scripts\activate.bat && uvicorn main:app --reload --port 8000"

echo [3/3] Demarrage du Frontend Streamlit...
start "Streamlit Frontend" cmd /k "call .venv\Scripts\activate.bat && streamlit run frontend/app.py"

echo.
echo ✅ Tous les services ont ete lances dans des fenetres separees !
echo L'interface Streamlit s'ouvrira bientot dans votre navigateur.
