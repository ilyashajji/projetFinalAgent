# 🏥 Système Multi-Agents Médical (Académique)

Plateforme d'orientation clinique multi-agents avec workflow Human-in-the-Loop (HITL), propulsée par **LangGraph**, **FastAPI**, **MCP (Model Context Protocol)**, et **Streamlit**.

> **⚠️ AVERTISSEMENT ÉTHIQUE :** Ce projet est un MVP à but académique. Le système génère des **orientations cliniques préliminaires** et ne produit aucun diagnostic définitif ni prescription. Il ne remplace en aucun cas une consultation médicale.

## 🚀 Fonctionnalités
- **Supervisor Agent** : Orchestre le graphe.
- **Diagnostic Agent** : Analyse les symptômes, propose des recommandations d'attente (outils LangChain) et interroge la base de connaissances médicale (MCP).
- **Physician Review (HITL)** : Interruption du graphe pour validation humaine par un médecin.
- **Report Agent** : Compilation du rapport final avec clause éthique stricte.
- **MCP Server** : Base de données locale de pathologies.
- **API FastAPI** : Endpoints REST pour le frontend.
- **Streamlit Frontend** : Interface Patient et Médecin.

## 📦 Installation (Windows / Python 3.13)

```bash
uv venv
uv pip install -r requirements.txt
```

*(Assurez-vous d'avoir défini la variable d'environnement `GROQ_API_KEY` dans un fichier `.env`)*

## 🚦 Démarrage

Le système nécessite 3 processus (terminaux séparés) :

### 1. Lancer le serveur MCP (Base de données)
```bash
python mcp_server/server.py
```

### 2. Lancer l'API FastAPI (Backend)
```bash
uvicorn backend.app.api:app --reload
```

### 3. Lancer le Frontend Streamlit
```bash
streamlit run frontend/app.py
```

## 🧪 Tests Unitaires
Un script de test bout-en-bout est fourni pour valider le graphe LangGraph.
```bash
python test_graph.py --with-llm
```
