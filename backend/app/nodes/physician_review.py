from langgraph.types import interrupt
from app.state import MedicalState


def physician_review_node(state: MedicalState) -> MedicalState:
    """
    Nœud Human-in-the-Loop (HITL) — Validation médecin.

    Interrompt l'exécution du graphe et attend que le médecin
    fournisse sa conduite à tenir via l'API (POST /consultation/resume).

    L'état est persisté par le checkpointer pendant l'interruption.
    La reprise se fait via graph.invoke(Command(resume=physician_input), config=...).

    ⚠️  Ce nœud ne s'exécute PAS sans checkpointer configuré sur le graphe.
    """
    # Affichage de la synthèse au médecin (transmise via l'API frontend)
    physician_input: str = interrupt(
        {
            "action": "physician_review_required",
            "diagnostic_summary": state.get("diagnostic_summary", ""),
            "interim_care": state.get("interim_care", ""),
            "message": (
                "Veuillez examiner la synthèse clinique préliminaire "
                "et fournir votre conduite à tenir."
            ),
        }
    )

    # Stocker la validation médecin dans le champ correct du State
    return {
        "physician_treatment": physician_input,
        "next": "report_agent",
    }