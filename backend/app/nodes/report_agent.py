from langchain_groq import ChatGroq
from app.state import MedicalState

llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.2)

ETHICAL_DISCLAIMER = (
    "\n\n---\n"
    "⚠️ AVERTISSEMENT ÉTHIQUE : Ce document est une orientation clinique "
    "préliminaire à caractère académique. "
    "Il ne constitue en aucun cas un diagnostic définitif, une prescription "
    "médicale ou un traitement garanti. "
    "Ce système ne remplace pas une consultation médicale auprès d'un "
    "professionnel de santé qualifié."
)


def report_node(state: MedicalState) -> MedicalState:
    """
    Génère le rapport final de l'orientation clinique.

    Compile :
    - La synthèse clinique préliminaire (DiagnosticAgent)
    - Les recommandations intermédiaires de soins
    - La conduite à tenir validée par le médecin (HITL)

    Le rapport inclut obligatoirement la clause éthique de non-substitution.
    """
    diagnostic_summary = state.get("diagnostic_summary", "Non disponible")
    interim_care = state.get("interim_care", "Non disponible")
    # Correction critique : lire physician_treatment (non physician_notes)
    physician_treatment = state.get("physician_treatment", "Non disponible")

    prompt = f"""Tu es un assistant de synthèse clinique académique.

Génère un rapport d'orientation clinique structuré à partir des éléments suivants.

IMPORTANT :
- Utilise uniquement les termes : "orientation clinique préliminaire", "synthèse clinique", "recommandation intermédiaire"
- N'utilise JAMAIS : "diagnostic définitif", "prescription", "traitement médical garanti"
- Le rapport est à usage académique uniquement

---
SYNTHÈSE CLINIQUE PRÉLIMINAIRE :
{diagnostic_summary}

---
RECOMMANDATIONS INTERMÉDIAIRES DE SOINS :
{interim_care}

---
CONDUITE À TENIR VALIDÉE PAR LE MÉDECIN :
{physician_treatment}

---

Structure le rapport avec les sections :
1. Résumé de l'orientation clinique préliminaire
2. Recommandations intermédiaires
3. Conduite à tenir recommandée
4. Prochaines étapes suggérées
"""

    response = llm.invoke(prompt)
    final_report = response.content + ETHICAL_DISCLAIMER

    return {
        "final_report": final_report,
        "next": "FINISH",
    }