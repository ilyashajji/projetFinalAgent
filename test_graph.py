"""
test_graph.py — Test bout-en-bout du workflow LangGraph médical.

Vérifie :
1. Le graphe compile correctement
2. Le workflow démarre et atteint le DiagnosticAgent
3. L'interrupt() se déclenche au PhysicianReview (HITL)
4. La reprise via Command(resume=...) fonctionne
5. Le ReportAgent génère un rapport avec clause éthique
6. Le graphe atteint FINISH

Usage :
    python test_graph.py             (test basique sans LLM)
    python test_graph.py --with-llm  (test complet avec Groq, nécessite GROQ_API_KEY)
"""

import sys
import os
import uuid

# Ajouter le dossier backend au path pour résoudre les imports `app.*`
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

from dotenv import load_dotenv
load_dotenv()


def test_graph_compilation():
    """Test 1 : Le graphe compile sans erreur."""
    from app.graph import graph
    assert graph is not None
    print("✅ Test 1 PASS — Le graphe compile correctement")
    return graph


def test_graph_structure(graph):
    """Test 2 : Le graphe contient tous les nœuds attendus."""
    # Vérifier que les nodes sont enregistrés
    node_names = set(graph.get_graph().nodes.keys())
    expected = {"supervisor", "diagnostic_agent", "physician_review", "report_agent"}

    # LangGraph ajoute automatiquement __start__ et __end__
    for name in expected:
        assert name in node_names, f"❌ Node manquant : {name}"

    print(f"✅ Test 2 PASS — Tous les nœuds présents : {expected}")


def test_hitl_interrupt_and_resume(graph):
    """Test 3 : Workflow complet avec interrupt HITL + resume."""
    from langgraph.types import Command
    from langchain_core.messages import HumanMessage

    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    initial_state = {
        "messages": [
            HumanMessage(content="Fièvre à 39°C depuis 3 jours"),
            HumanMessage(content="Toux sèche persistante"),
            HumanMessage(content="Fatigue intense"),
        ],
        "question_count": 0,
    }

    print(f"\n📋 Démarrage du workflow (thread_id: {thread_id[:8]}...)")

    # ── Première invocation : devrait s'arrêter au physician_review ──
    result = graph.invoke(initial_state, config=config)

    # Vérifier l'état après interruption
    state_snapshot = graph.get_state(config)

    print(f"   État après invoke : next = {state_snapshot.next}")
    print(f"   Tâches en attente : {state_snapshot.tasks}")

    # Vérifier que le graphe est interrompu au physician_review
    assert len(state_snapshot.next) > 0, "❌ Le graphe n'est pas interrompu"
    print("✅ Test 3a PASS — Le graphe est interrompu (HITL activé)")

    # Vérifier que diagnostic_summary a été rempli
    current_values = state_snapshot.values
    assert "diagnostic_summary" in current_values, "❌ diagnostic_summary manquant"
    assert len(current_values["diagnostic_summary"]) > 0
    print("✅ Test 3b PASS — diagnostic_summary généré par le DiagnosticAgent")

    # Vérifier interim_care
    assert "interim_care" in current_values, "❌ interim_care manquant"
    print("✅ Test 3c PASS — interim_care généré")

    # ── Reprise : simuler la validation médecin ────────────────────
    physician_treatment = (
        "Orientation clinique : syndrome grippal probable. "
        "Recommandation intermédiaire : repos, hydratation, paracétamol si besoin. "
        "Réévaluation à 48h. Ce système ne remplace pas une consultation médicale."
    )

    print(f"\n👨‍⚕️ Reprise HITL — Médecin fournit sa conduite à tenir...")

    result = graph.invoke(
        Command(resume=physician_treatment),
        config=config,
    )

    # Vérifier l'état final
    final_state = graph.get_state(config)

    print(f"   État final : next = {final_state.next}")

    # Le graphe devrait être terminé (next vide = END atteint)
    assert len(final_state.next) == 0, f"❌ Le graphe n'est pas terminé : {final_state.next}"
    print("✅ Test 3d PASS — Le graphe a atteint END après resume")

    # Vérifier physician_treatment
    final_values = final_state.values
    assert "physician_treatment" in final_values, "❌ physician_treatment manquant"
    print("✅ Test 3e PASS — physician_treatment enregistré")

    # Vérifier le rapport final
    assert "final_report" in final_values, "❌ final_report manquant"
    assert len(final_values["final_report"]) > 0
    print("✅ Test 3f PASS — final_report généré")

    # Vérifier la clause éthique dans le rapport
    report = final_values["final_report"]
    assert "ne remplace pas une consultation médicale" in report, (
        "❌ Clause éthique absente du rapport final"
    )
    print("✅ Test 3g PASS — Clause éthique présente dans le rapport")

    # ── Affichage du rapport ────────────────────────────────────────
    print("\n" + "=" * 60)
    print("📄 RAPPORT FINAL")
    print("=" * 60)
    print(report[:500] + "..." if len(report) > 500 else report)
    print("=" * 60)

    return final_values


def test_structure_only():
    """Tests sans LLM (vérification structure uniquement)."""
    print("\n🔍 Mode structure uniquement (sans LLM)\n")
    graph = test_graph_compilation()
    test_graph_structure(graph)
    print("\n✅ Tous les tests structure passés !")
    print("💡 Pour le test complet avec LLM : python test_graph.py --with-llm")


def test_full():
    """Tests complets avec LLM (nécessite GROQ_API_KEY)."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("❌ GROQ_API_KEY non définie. Définissez-la dans .env ou l'environnement.")
        print("   Exemple : set GROQ_API_KEY=gsk_...")
        sys.exit(1)

    print(f"\n🔬 Mode complet (avec LLM, clé: {api_key[:8]}...)\n")
    graph = test_graph_compilation()
    test_graph_structure(graph)
    test_hitl_interrupt_and_resume(graph)
    print("\n🎉 Tous les tests passés avec succès !")


if __name__ == "__main__":
    if "--with-llm" in sys.argv:
        test_full()
    else:
        test_structure_only()
