from langchain_core.tools import tool

@tool
def ask_patient(question: str) -> str:
    """
    Pose une question supplémentaire au patient pour affiner l'orientation clinique.
    Utilisez cet outil uniquement lorsque vous avez besoin d'informations manquantes cruciales.
    Ne posez pas plus de 5 questions au total durant la session.
    """
    # Dans un environnement réel avec interface conversationnelle (ex: WhatsApp/Chat),
    # cet outil mettrait le graphe en pause (interrupt) pour attendre la réponse du patient.
    # Pour ce MVP académique, l'outil sert à structurer la demande de l'agent
    # qui sera affichée dans le frontend.
    return f"[Demande au patient] : {question}"