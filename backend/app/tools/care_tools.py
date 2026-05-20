from langchain_core.tools import tool

@tool
def recommend_interim_care(symptoms: str) -> str:
    """
    Génère des recommandations de soins intermédiaires basées sur les symptômes.
    ATTENTION : Ceci ne doit pas être une prescription.
    Il s'agit uniquement de recommandations d'attente (hydratation, repos, etc.).
    """
    symptoms_lower = symptoms.lower()
    recommendations = ["- Repos général"]
    
    if "fièvre" in symptoms_lower or "fievre" in symptoms_lower:
        recommendations.append("- Hydratation régulière et abondante")
        recommendations.append("- Découvrir le patient si la température est élevée")
        
    if "toux" in symptoms_lower:
        recommendations.append("- Boissons chaudes (ex: thé au miel)")
        recommendations.append("- Aérer la pièce régulièrement")
        
    if "douleur" in symptoms_lower:
        recommendations.append("- Éviter les efforts physiques intenses")
        
    recommendations.append("- Consulter un professionnel de santé en cas d'aggravation")
    
    return "\n".join(recommendations)