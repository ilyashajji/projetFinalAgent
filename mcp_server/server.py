import os
import json
from mcp.server.fastmcp import FastMCP

# Initialisation du serveur MCP
mcp = FastMCP("MedicalServer")

# Chargement d'une mini-base de données locale (mock)
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(DATA_DIR, exist_ok=True)

# Données fictives pour le projet académique
mock_db = {
    "grippe": {
        "symptômes_typiques": ["fièvre", "toux", "fatigue intense", "courbatures"],
        "gravité_potentielle": "modérée",
        "orientation": "médecin généraliste"
    },
    "covid": {
        "symptômes_typiques": ["fièvre", "toux", "perte de goût", "difficultés respiratoires"],
        "gravité_potentielle": "variable",
        "orientation": "test PCR, isolement, consultation si difficultés respiratoires"
    },
    "migraine": {
        "symptômes_typiques": ["céphalée unilatérale", "nausées", "photophobie"],
        "gravité_potentielle": "faible à modérée",
        "orientation": "repos dans le noir, antalgiques usuels, consultation si inhabituel"
    }
}

# Sauvegarder la base mockée dans le dossier data pour la forme
db_path = os.path.join(DATA_DIR, "medical_db.json")
if not os.path.exists(db_path):
    with open(db_path, "w", encoding="utf-8") as f:
        json.dump(mock_db, f, indent=4, ensure_ascii=False)


@mcp.tool()
def search_medical_info(symptom_or_disease: str) -> str:
    """
    Recherche des informations de base sur un symptôme ou une pathologie
    dans la base de données académique locale.
    """
    term = symptom_or_disease.lower()
    
    # Recherche simple
    for key, data in mock_db.items():
        if key in term or term in key:
            return (
                f"Informations pour '{key}' :\n"
                f"- Symptômes typiques : {', '.join(data['symptômes_typiques'])}\n"
                f"- Gravité : {data['gravité_potentielle']}\n"
                f"- Orientation recommandée : {data['orientation']}"
            )
            
    return f"Aucune information précise trouvée pour '{symptom_or_disease}' dans la base académique."


if __name__ == "__main__":
    # Lancement du serveur MCP sur le transport par défaut (stdio)
    print("Démarrage du serveur FastMCP 'MedicalServer' sur stdio...")
    mcp.run(transport="stdio")