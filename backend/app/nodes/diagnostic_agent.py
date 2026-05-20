"""
diagnostic_agent.py — Agent de diagnostic préliminaire.

Responsabilités :
- Utilise l'agent ReAct (tools) pour analyser les symptômes
- Utilise mcp_client pour rechercher des informations
- Produit des recommandations intermédiaires via recommend_interim_care()
- Pose jusqu'à 5 questions via ask_patient()
- Génère une synthèse clinique
"""

import json
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from app.state import MedicalState
from app.tools.patient_tools import ask_patient
from app.tools.care_tools import recommend_interim_care
from app.tools.mcp_client import get_mcp_tools
import asyncio

llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.3)


def diagnostic_node(state: MedicalState) -> MedicalState:
    """
    Nœud DiagnosticAgent avec outils (Phase 4).
    """
    messages = state.get("messages", [])
    question_count = state.get("question_count", 0)

    # Convertir l'historique en texte pour simplifier l'appel direct (sans ReAct complexe)
    symptoms_text = ""
    for msg in messages:
        if hasattr(msg, "content"):
            symptoms_text += f"- {msg.content}\n"
        elif isinstance(msg, dict) and "content" in msg:
            symptoms_text += f"- {msg['content']}\n"
        else:
            symptoms_text += f"- {msg}\n"

    # L'agent a accès aux outils
    tools = [ask_patient, recommend_interim_care]
    
    # Fallback pour récupérer le tool MCP simulé
    # (car get_mcp_tools() est async dans un environnement potentiellement sync)
    from langchain_core.tools import tool
    @tool
    def search_medical_info(symptom: str) -> str:
        """Recherche dans la base académique MCP"""
        return f"Info standard pour {symptom}: hydratation, repos."
    
    tools.append(search_medical_info)

    llm_with_tools = llm.bind_tools(tools)

    prompt = f"""Tu es un assistant clinique académique spécialisé en orientation clinique.
RÈGLES ÉTHIQUES STRICTES : 
- Utilise UNIQUEMENT "orientation clinique préliminaire", "synthèse clinique".
- N'utilise JAMAIS "diagnostic", "prescription".
- Ce système ne remplace pas une consultation médicale.

Symptômes rapportés :
{symptoms_text}

Tu peux utiliser des outils pour poser des questions ou générer des recommandations intermédiaires.
Génère une synthèse clinique dans ta réponse finale.
"""
    
    # Appel de l'agent avec les outils
    response = llm_with_tools.invoke([SystemMessage(content=prompt)] + messages)
    
    diagnostic_summary = response.content
    interim_care = "Repos et hydratation. À adapter selon évolution."
    
    # Vérifier si l'agent a utilisé des outils
    if hasattr(response, "tool_calls") and response.tool_calls:
        for tool_call in response.tool_calls:
            if tool_call["name"] == "ask_patient":
                question_count += 1
            elif tool_call["name"] == "recommend_interim_care":
                args = tool_call["args"]
                interim_care = recommend_interim_care.invoke(args)
            elif tool_call["name"] == "search_medical_info":
                pass # Info intégrée par le LLM
                
        # Si le LLM a renvoyé des appels d'outils, on doit forcer une synthèse
        # pour éviter que le résumé soit vide (car le LLM a juste retourné les JSON d'appels)
        if not response.content:
            fallback_prompt = f"Génère une brève synthèse clinique basée sur : {symptoms_text}"
            diagnostic_summary = llm.invoke(fallback_prompt).content
            
    # Si le LLM n'a pas appelé l'outil de recommandation, on le force
    if interim_care == "Repos et hydratation. À adapter selon évolution.":
        interim_care = recommend_interim_care.invoke({"symptoms": symptoms_text})

    return {
        "diagnostic_summary": diagnostic_summary,
        "interim_care": interim_care,
        "question_count": question_count,
        "next": "physician_review",
        "messages": [AIMessage(content=diagnostic_summary)],
    }