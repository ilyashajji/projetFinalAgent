"""
graph.py — Graphe LangGraph du workflow clinique multi-agents.

Workflow :
    START → Supervisor → DiagnosticAgent → Supervisor
          → PhysicianReview (HITL interrupt) → Supervisor
          → ReportAgent → END

Le Supervisor utilise un conditional_edge basé sur state["next"]
pour router vers le prochain nœud.
"""

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from .state import MedicalState
from .nodes.supervisor import supervisor_node, route_from_supervisor
from .nodes.diagnostic_agent import diagnostic_node
from .nodes.physician_review import physician_review_node
from .nodes.report_agent import report_node

# ── Construction du graphe ──────────────────────────────────────────

workflow = StateGraph(MedicalState)

# Ajout des nœuds (noms conformes au MedicalState.next)
workflow.add_node("supervisor", supervisor_node)
workflow.add_node("diagnostic_agent", diagnostic_node)
workflow.add_node("physician_review", physician_review_node)
workflow.add_node("report_agent", report_node)

# Point d'entrée
workflow.set_entry_point("supervisor")

# ── Routing conditionnel depuis le Supervisor ───────────────────────
# Le Supervisor écrit state["next"], cette fonction le lit et route.
workflow.add_conditional_edges(
    "supervisor",
    route_from_supervisor,
    {
        "diagnostic_agent": "diagnostic_agent",
        "physician_review": "physician_review",
        "report_agent": "report_agent",
        "FINISH": END,
    },
)

# Après chaque nœud métier → retour au Supervisor pour re-routing
workflow.add_edge("diagnostic_agent", "supervisor")
workflow.add_edge("physician_review", "supervisor")
workflow.add_edge("report_agent", "supervisor")

# ── Compilation avec checkpointer (requis pour HITL) ────────────────
memory = MemorySaver()
graph = workflow.compile(checkpointer=memory)