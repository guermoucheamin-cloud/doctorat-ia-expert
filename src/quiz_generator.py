"""Validation et présentation d'une banque simple de QCM.

Ce module ne génère pas encore de questions avec un modèle d'IA :
il vérifie et met en forme des questions rédigées par un auteur.
"""

from typing import Any


def validate_question(question: dict[str, Any]) -> None:
    """Valide le schéma minimal d'une question à choix multiple."""
    required = {"id", "topic", "prompt", "choices", "answer"}
    missing = required - question.keys()
    if missing:
        raise ValueError(f"Champs manquants : {', '.join(sorted(missing))}")

    choices = question["choices"]
    if not isinstance(choices, dict) or len(choices) < 2:
        raise ValueError("choices doit être un dictionnaire d'au moins deux choix.")
    if question["answer"] not in choices:
        raise ValueError("answer doit correspondre à une clé de choices.")
    if not question["prompt"].strip():
        raise ValueError("prompt ne peut pas être vide.")


def format_question(question: dict[str, Any]) -> str:
    """Retourne l'énoncé et les choix sans révéler la réponse."""
    validate_question(question)
    lines = [f"[{question['topic']}] {question['prompt']}"]
    lines.extend(f"{key}. {value}" for key, value in question["choices"].items())
    return "\n".join(lines)
