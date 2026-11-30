"""Fonctions de notation pour les évaluations et examens blancs."""


def calculate_score(correct: int, total: int, maximum: float = 20.0) -> float:
    """Calcule une note proportionnelle.

    Args:
        correct: Nombre de réponses correctes ou points obtenus.
        total: Nombre total de questions ou points possibles.
        maximum: Note maximale, 20 par défaut.

    Raises:
        ValueError: Si les valeurs sont hors limites ou incohérentes.
    """
    if not isinstance(correct, int) or isinstance(correct, bool):
        raise TypeError("correct doit être un entier.")
    if not isinstance(total, int) or isinstance(total, bool):
        raise TypeError("total doit être un entier.")
    if total <= 0:
        raise ValueError("total doit être strictement positif.")
    if correct < 0 or correct > total:
        raise ValueError("correct doit être compris entre 0 et total.")
    if maximum <= 0:
        raise ValueError("maximum doit être strictement positif.")
    return round(maximum * correct / total, 2)


def performance_level(score: float) -> str:
    """Retourne une appréciation indicative pour une note sur 20."""
    if not 0 <= score <= 20:
        raise ValueError("score doit être compris entre 0 et 20.")
    if score < 8:
        return "Connaissances insuffisantes"
    if score < 11:
        return "Niveau fragile"
    if score < 14:
        return "Niveau intermédiaire"
    if score < 17:
        return "Bon niveau"
    if score < 19:
        return "Très bon niveau"
    return "Excellente maîtrise"
