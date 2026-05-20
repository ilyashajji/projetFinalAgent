"""
api.py — API FastAPI pour le système multi-agents médical.

Fournit les endpoints requis pour gérer les sessions de consultation,
démarrer le graphe, reprendre après l'interruption HITL et récupérer
les rapports.
"""

import uuid
from typing import List, Optional, Dict, Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from langgraph.types import Command
from langchain_core.messages import HumanMessage

from .graph import graph
from .state import MedicalState

# ── Initialisation de l'application FastAPI ──────────────────────────

app = FastAPI(
    title="API Multi-Agents Médical",
    description="Plateforme d'orientation clinique avec Human-in-the-Loop",
    version="1.0.0",
)

# Configuration CORS pour autoriser le frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En production, restreindre aux domaines du frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Modèles Pydantic (Task 3.1) ────────────────────────────────────

class SessionResponse(BaseModel):
    thread_id: str
    message: str

class StartConsultationRequest(BaseModel):
    thread_id: str
    symptoms: List[str] = Field(..., min_length=1, description="Liste des symptômes initiaux")

class ResumeConsultationRequest(BaseModel):
    thread_id: str
    physician_treatment: str = Field(..., description="Conduite à tenir validée par le médecin")

class StateResponse(BaseModel):
    thread_id: str
    next_node: List[str]
    is_interrupted: bool
    values: Dict[str, Any]

class ReportResponse(BaseModel):
    thread_id: str
    final_report: str


# ── Endpoints ──────────────────────────────────────────────────────

@app.get("/")
def home():
    """Health check"""
    return {"status": "running", "service": "Medical Multi-Agent API"}


@app.post("/sessions/start", response_model=SessionResponse)
def start_session():
    """
    Task 3.2 — Initialise une nouvelle session patient.
    Génère un UUID (thread_id) qui sera utilisé pour le checkpointer LangGraph.
    """
    thread_id = str(uuid.uuid4())
    return SessionResponse(
        thread_id=thread_id,
        message="Session initialisée. Utilisez ce thread_id pour démarrer la consultation."
    )


@app.post("/consultation/start")
def start_consultation(req: StartConsultationRequest):
    """
    Task 3.3 — Démarre le workflow LangGraph pour un thread donné.
    Passe les symptômes initiaux à l'agent.
    """
    config = {"configurable": {"thread_id": req.thread_id}}
    
    # Vérifier si l'état existe déjà
    current_state = graph.get_state(config)
    if current_state.values:
        raise HTTPException(status_code=400, detail="Une consultation a déjà été démarrée pour ce thread_id.")

    # Formater les symptômes en HumanMessages
    messages = [HumanMessage(content=symp) for symp in req.symptoms]
    
    initial_state = {
        "messages": messages,
        "question_count": 0,
    }

    try:
        # Lancer le graphe. Il s'arrêtera à l'interrupt() dans physician_review
        graph.invoke(initial_state, config=config)
        
        # Récupérer l'état après exécution
        new_state = graph.gxet_state(config)
        
        return {
            "thread_id": req.thread_id,
            "status": "interrupted" if len(new_state.next) > 0 else "completed",
            "next_node": new_state.next,
            "message": "Consultation démarrée. En attente de validation médecin."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/consultation/resume")
def resume_consultation(req: ResumeConsultationRequest):
    """
    Task 3.4 — Reprend le workflow LangGraph après l'interruption HITL.
    Fournit la conduite à tenir du médecin au graphe.
    """
    config = {"configurable": {"thread_id": req.thread_id}}
    
    # Vérifier l'état actuel
    current_state = graph.get_state(config)
    if not current_state.values:
        raise HTTPException(status_code=404, detail="Consultation non trouvée.")
    
    if len(current_state.next) == 0:
        raise HTTPException(status_code=400, detail="La consultation est déjà terminée.")
        
    if "physician_review" not in current_state.next:
        raise HTTPException(status_code=400, detail="Le graphe n'est pas en attente de validation médecin.")

    try:
        # Reprendre l'exécution en passant l'input du médecin via Command(resume=...)
        graph.invoke(Command(resume=req.physician_treatment), config=config)
        
        new_state = graph.get_state(config)
        
        return {
            "thread_id": req.thread_id,
            "status": "completed" if len(new_state.next) == 0 else "in_progress",
            "message": "Consultation reprise avec succès. Rapport généré."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/consultation/{thread_id}", response_model=StateResponse)
def get_consultation_state(thread_id: str):
    """
    Task 3.5 — Récupère l'état courant de la consultation.
    """
    config = {"configurable": {"thread_id": thread_id}}
    state = graph.get_state(config)
    
    if not state.values:
        raise HTTPException(status_code=404, detail="Consultation non trouvée.")
        
    # Convertir les messages pour la sérialisation JSON
    values_copy = state.values.copy()
    if "messages" in values_copy:
        values_copy["messages"] = [
            {"type": msg.type, "content": msg.content} 
            if hasattr(msg, "type") else msg 
            for msg in values_copy["messages"]
        ]
        
    return StateResponse(
        thread_id=thread_id,
        next_node=list(state.next),
        is_interrupted=len(state.next) > 0,
        values=values_copy
    )


@app.get("/consultation/{thread_id}/report", response_model=ReportResponse)
def get_consultation_report(thread_id: str):
    """
    Task 3.6 — Récupère le rapport final si le graphe est terminé.
    """
    config = {"configurable": {"thread_id": thread_id}}
    state = graph.get_state(config)
    
    if not state.values:
        raise HTTPException(status_code=404, detail="Consultation non trouvée.")
        
    if "final_report" not in state.values:
        raise HTTPException(status_code=400, detail="Le rapport n'est pas encore disponible. La consultation est en cours.")
        
    return ReportResponse(
        thread_id=thread_id,
        final_report=state.values["final_report"]
    )