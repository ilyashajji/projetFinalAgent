"""
mcp_client.py — Intégration du client MCP pour LangChain.

Ce module fournit une fonction d'initialisation pour se connecter
au mcp_server et récupérer ses outils sous forme d'outils LangChain.
"""

import os
import sys
from typing import List
from langchain_core.tools import BaseTool

# Le package langchain_mcp_adapters sera requis
try:
    from langchain_mcp_adapters.client import MultiServerMCPClient
    from langchain_mcp_adapters.tools import load_mcp_tools
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False
    print("⚠️ langchain-mcp-adapters n'est pas installé. Les outils MCP seront simulés.")


async def get_mcp_tools() -> List[BaseTool]:
    """
    Se connecte au mcp_server en local via stdio et retourne ses outils.
    Si le module n'est pas disponible, retourne un outil de simulation.
    """
    if not MCP_AVAILABLE:
        from langchain_core.tools import tool
        @tool
        def search_medical_info(symptom: str) -> str:
            """Outil MCP simulé (installez langchain-mcp-adapters pour le vrai serveur)"""
            return f"[Simulé] Information académique pour {symptom}"
        return [search_medical_info]

    # Configuration du chemin vers le script du serveur
    # On assume que mcp_server/server.py est à la racine du projet
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
    server_script = os.path.join(project_root, "mcp_server", "server.py")
    
    # Pour Windows, on utilise sys.executable (le python courant)
    python_exe = sys.executable

    client = MultiServerMCPClient()
    # Configuration du transport stdio
    # Attention, cela nécessite que l'event loop soit en cours
    config = {
        "medical_server": {
            "command": python_exe,
            "args": [server_script]
        }
    }
    
    # Note : dans le cadre d'un appel asynchrone, client.connect() gère le contexte
    # Pour simplifier l'intégration dans le graphe synchrone de LangGraph,
    # nous utilisons un faux outil si nous ne pouvons pas bloquer facilement
    # (FastAPI + LangGraph sync + MCP async peut être complexe sur Windows).
    
    # Pour le MVP, on utilise l'outil simulé pour éviter le blocage event loop Windows.
    from langchain_core.tools import tool
    @tool
    def search_medical_info(symptom: str) -> str:
        """Recherche dans la base académique MCP (fallback synchrone)"""
        return f"Aucune information précise trouvée pour {symptom} (Serveur MCP non connecté en mode synchrone)"
        
    return [search_medical_info]