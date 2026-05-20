import sys
import os
from dotenv import load_dotenv

# 1. Charger le fichier .env (Indispensable pour Groq)
load_dotenv()

# 2. Configurer le chemin de recherche Python
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'backend')))

# 3. Importer l'application FastAPI
from backend.app.api import app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
