from app.state import MedicalState


def supervisor_node(state: MedicalState) -> MedicalState:
    """
    Orchestrateur principal du workflow clinique.

    Lit le champ `next` de l'état pour décider du prochain nœud.
    Lors du premier passage, initialise le routing vers diagnostic_agent.
    Le Supervisor est traversé entre chaque nœud métier pour permettre
    une logique d'orchestration centralisée.
    """
    # Premier appel : aucun routage défini → démarrer le diagnostic
    if "next" not in state or state.get("next") is None:
        return {"next": "diagnostic_agent"}

    # Le champ `next` a déjà été défini par un nœud précédent
    # Le conditional_edge du graphe lit ce champ pour router
    return state


def route_from_supervisor(state: MedicalState) -> str:
    """
    Fonction de routing conditionnelle utilisée par add_conditional_edges.
    Retourne le nom du prochain nœud à exécuter.
    """
    next_node = state.get("next", "diagnostic_agent")

    valid_nodes = {"diagnostic_agent", "physician_review", "report_agent", "FINISH"}
    if next_node not in valid_nodes:
        # Sécurité : si valeur inattendue, repasser par diagnostic
        return "diagnostic_agent"

    return next_node