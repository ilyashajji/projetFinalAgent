"""
app.py — Frontend Streamlit pour le système multi-agents médical.

Ce frontend communique avec l'API FastAPI (backend).
Il gère 3 rôles/vues principaux :
1. Accueil / Démarrage
2. Vue Patient (Saisie des symptômes)
3. Vue Médecin (Validation HITL et Rapport final)
"""

import streamlit as st
import requests
import time

# Configuration
API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Système Multi-Agents Médical",
    page_icon="🏥",
    layout="centered"
)

# ── Variables d'état ────────────────────────────────────────────────

if "thread_id" not in st.session_state:
    st.session_state.thread_id = None
if "workflow_status" not in st.session_state:
    st.session_state.workflow_status = "idle" # idle, running, interrupted, completed
if "role" not in st.session_state:
    st.session_state.role = "patient" # patient ou doctor

# ── Fonctions API ───────────────────────────────────────────────────

def start_session():
    try:
        res = requests.post(f"{API_URL}/sessions/start")
        if res.status_code == 200:
            st.session_state.thread_id = res.json()["thread_id"]
            st.session_state.workflow_status = "session_created"
            st.success("Session créée avec succès !")
        else:
            st.error(f"Erreur: {res.text}")
    except Exception as e:
        st.error(f"Erreur de connexion à l'API: {e}")

def start_consultation(symptoms_text):
    symptoms = [s.strip() for s in symptoms_text.split(",") if s.strip()]
    if not symptoms:
        st.warning("Veuillez saisir au moins un symptôme.")
        return
        
    try:
        payload = {"thread_id": st.session_state.thread_id, "symptoms": symptoms}
        with st.spinner("Analyse par le DiagnosticAgent en cours..."):
            res = requests.post(f"{API_URL}/consultation/start", json=payload)
            
            if res.status_code == 200:
                data = res.json()
                st.session_state.workflow_status = data["status"]
                st.rerun()
            else:
                st.error(f"Erreur: {res.text}")
    except Exception as e:
        st.error(f"Erreur: {e}")

def get_state():
    try:
        res = requests.get(f"{API_URL}/consultation/{st.session_state.thread_id}")
        if res.status_code == 200:
            return res.json()
    except Exception:
        pass
    return None

def submit_physician_review(treatment):
    if not treatment.strip():
        st.warning("Veuillez saisir la conduite à tenir.")
        return
        
    try:
        payload = {"thread_id": st.session_state.thread_id, "physician_treatment": treatment}
        with st.spinner("Génération du rapport final en cours..."):
            res = requests.post(f"{API_URL}/consultation/resume", json=payload)
            
            if res.status_code == 200:
                data = res.json()
                st.session_state.workflow_status = data["status"]
                st.rerun()
            else:
                st.error(f"Erreur: {res.text}")
    except Exception as e:
        st.error(f"Erreur: {e}")


# ── Interface UI ────────────────────────────────────────────────────

st.title("🏥 Plateforme d'Orientation Clinique")
st.markdown("""
> **⚠️ AVERTISSEMENT ÉTHIQUE :** Ce système est un projet académique. 
> Il produit des orientations cliniques préliminaires et **ne remplace en aucun cas une vraie consultation médicale.**
""")

st.sidebar.title("Paramètres")
st.session_state.role = st.sidebar.radio("Sélectionnez votre vue :", ["🧑‍⚕️ Patient", "👨‍⚕️ Médecin"])

if st.session_state.thread_id:
    st.sidebar.info(f"Session: `{st.session_state.thread_id[:8]}...`")
    if st.sidebar.button("Nouvelle session"):
        st.session_state.thread_id = None
        st.session_state.workflow_status = "idle"
        st.rerun()

# ----------------- VUE PATIENT -----------------
if st.session_state.role == "🧑‍⚕️ Patient":
    st.header("Interface Patient")
    
    if st.session_state.thread_id is None:
        st.write("Bienvenue. Veuillez démarrer une nouvelle session pour commencer.")
        if st.button("Démarrer une session", type="primary"):
            start_session()
            
    elif st.session_state.workflow_status in ["session_created"]:
        st.write("Décrivez vos symptômes initiaux (séparés par des virgules) :")
        symptoms_input = st.text_area("Exemple: fièvre, toux sèche, fatigue", height=100)
        
        if st.button("Soumettre au DiagnosticAgent", type="primary"):
            start_consultation(symptoms_input)
            
    elif st.session_state.workflow_status == "interrupted":
        st.success("✅ Vos symptômes ont été analysés par notre agent IA.")
        st.info("Le dossier est actuellement en attente de validation par un médecin (Human-in-the-Loop).")
        
        # Afficher les recommandations intermédiaires
        state = get_state()
        if state and "interim_care" in state["values"]:
            st.subheader("💡 Recommandations d'attente")
            st.write(state["values"]["interim_care"])
            st.caption("Ces recommandations ne sont pas une prescription médicale.")
            
    elif st.session_state.workflow_status == "completed":
        st.success("✅ Le médecin a validé votre dossier et le rapport est disponible.")
        state = get_state()
        if state and "final_report" in state["values"]:
            with st.expander("Voir le rapport final", expanded=True):
                st.markdown(state["values"]["final_report"])

# ----------------- VUE MÉDECIN -----------------
elif st.session_state.role == "👨‍⚕️ Médecin":
    st.header("Interface Médecin (Validation HITL)")
    
    if st.session_state.thread_id is None:
        st.info("Aucune session active. Le patient doit d'abord démarrer la consultation.")
        
    elif st.session_state.workflow_status == "interrupted":
        state = get_state()
        if state:
            st.warning("⚠️ Action requise : Un dossier patient attend votre validation.")
            
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Synthèse IA (DiagnosticAgent)")
                st.write(state["values"].get("diagnostic_summary", "Non disponible"))
                
            with col2:
                st.subheader("Recommandations Intermédiaires (IA)")
                st.write(state["values"].get("interim_care", "Non disponible"))
                
            st.divider()
            st.subheader("Conduite à tenir (Validation)")
            st.write("Saisissez votre validation et la conduite à tenir finale :")
            treatment_input = st.text_area(
                "Votre expertise médicale...", 
                value="Orientation clinique validée. Recommandation: ...",
                height=150
            )
            
            if st.button("Valider et Générer le Rapport", type="primary"):
                submit_physician_review(treatment_input)
                
    elif st.session_state.workflow_status == "completed":
        st.success("Dossier traité et clôturé.")
        state = get_state()
        if state and "final_report" in state["values"]:
            st.subheader("Rapport Final (ReportAgent)")
            st.markdown(state["values"]["final_report"])
            
    else:
        st.info("Le patient est en train de saisir ses symptômes.")
