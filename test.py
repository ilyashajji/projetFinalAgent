from backend.app.graph import graph

state = {
    "messages": ["Fièvre", "Toux", "Fatigue"],
    "question_count": 0
}

result = graph.invoke(state)

print("\n===== DIAGNOSTIC =====\n")
print(result["diagnostic_summary"])