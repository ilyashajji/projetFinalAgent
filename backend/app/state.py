from typing import Annotated, Optional
from typing_extensions import TypedDict, Literal
from langgraph.graph.message import add_messages


class MedicalState(TypedDict, total=False):
    """
    État partagé du workflow clinique multi-agents.
    Chaque champ est optionnel (total=False) pour permettre
    des mises à jour partielles à chaque nœud du graphe.
    """
    # Historique des messages (réducteur add_messages = append)
    messages: Annotated[list, add_messages]

    # Routage : valeur écrite par le Supervisor pour le conditional_edge
    next: Literal[
        "diagnostic_agent",
        "physician_review",
        "report_agent",
        "FINISH"
    ]

    # Identifiant de session patient
    patient_id: Optional[str]

    # Compteur de questions posées par le DiagnosticAgent (0 → 5)
    question_count: int

    # Recommandations intermédiaires (soins avant validation médecin)
    interim_care: str

    # Synthèse clinique préliminaire produite par le DiagnosticAgent
    diagnostic_summary: str

    # Conduite à tenir validée par le médecin (HITL)
    physician_treatment: str

    # Rapport final généré par le ReportAgent
    final_report: str