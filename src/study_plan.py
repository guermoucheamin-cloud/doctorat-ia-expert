"""Analyse de couverture des banques et recommandations de révision."""
from __future__ import annotations
from collections import Counter
from typing import Any


def coverage_report(questions: list[dict[str, Any]]) -> dict[str, Any]:
    counts = Counter(q.get("topic", "non classé") for q in questions)
    tracks = Counter(q.get("track", "non classé") for q in questions)
    return {"total_questions": len(questions), "by_topic": dict(sorted(counts.items())),
            "by_track": dict(sorted(tracks.items())),
            "least_covered_topics": [topic for topic, _ in sorted(counts.items(), key=lambda x: (x[1], x[0]))]}


def build_revision_plan(diagnostics: dict[str, dict[str, Any]],
                        target_accuracy: float = 0.8) -> list[dict[str, Any]]:
    """Classe les thèmes observés du plus prioritaire au moins prioritaire."""
    if not 0 < target_accuracy <= 1:
        raise ValueError("target_accuracy doit être dans ]0, 1].")
    plan = []
    for topic, stats in diagnostics.items():
        total = int(stats.get("total", 0))
        correct = int(stats.get("correct", 0))
        if total <= 0 or correct < 0 or correct > total:
            continue
        accuracy = correct / total
        plan.append({"topic": topic, "correct": correct, "total": total,
                     "accuracy": round(accuracy, 3),
                     "priority": "élevée" if accuracy < 0.5 else
                                 "moyenne" if accuracy < target_accuracy else "entretien",
                     "recommended_action": "Reprendre le cours et résoudre 5 exercices corrigés."
                         if accuracy < 0.5 else
                         "Faire un quiz ciblé puis un exercice d'application."
                         if accuracy < target_accuracy else
                         "Entretenir les acquis avec un problème de synthèse."})
    return sorted(plan, key=lambda item: (item["accuracy"], item["topic"]))
