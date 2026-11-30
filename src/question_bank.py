"""Chargement, filtrage et validation des banques de questions JSON."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

DEFAULT_BANK_DIR = Path(__file__).resolve().parent.parent / "data"
TRACK_FILES = {
    "ia": "questions_ia.json",
    "ro": "questions_ro.json",
    "communes": "questions_communes.json",
    "commun": "questions_communes.json",
    "common": "questions_communes.json",
    "all": None,
}

def load_bank(track: str = "all", bank_dir: str | Path | None = None) -> list[dict[str, Any]]:
    """Charge une banque ou fusionne les trois parcours pour track='all'."""
    key = track.strip().lower()
    if key not in TRACK_FILES:
        raise ValueError("Parcours inconnu. Utiliser 'ia', 'ro', 'communes' ou 'all'.")
    root = Path(bank_dir) if bank_dir is not None else DEFAULT_BANK_DIR
    filenames = ([TRACK_FILES[key]] if TRACK_FILES[key] else
                 ["questions_ia.json", "questions_ro.json", "questions_communes.json"])
    questions: list[dict[str, Any]] = []
    for filename in filenames:
        path = root / filename
        if not path.is_file():
            raise FileNotFoundError(f"Banque introuvable : {path}")
        payload = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict) or not isinstance(payload.get("questions"), list):
            raise ValueError(f"Format de banque invalide : {filename}")
        for question in payload["questions"]:
            validate_question(question)
            questions.append(question)
    ids = [q["id"] for q in questions]
    if len(ids) != len(set(ids)):
        raise ValueError("Identifiants de questions dupliqués dans la banque.")
    return questions

def validate_question(question: dict[str, Any]) -> None:
    required = {"id", "topic", "prompt", "choices", "answer"}
    missing = required - question.keys()
    if missing:
        raise ValueError(f"Champs manquants : {', '.join(sorted(missing))}")
    if not isinstance(question["choices"], dict) or len(question["choices"]) < 2:
        raise ValueError("choices doit contenir au moins deux propositions.")
    if question["answer"] not in question["choices"]:
        raise ValueError("La réponse attendue doit être une clé de choices.")
    if not isinstance(question["prompt"], str) or not question["prompt"].strip():
        raise ValueError("prompt ne peut pas être vide.")

def filter_questions(questions: list[dict[str, Any]], topic: str | None = None,
                     difficulty: str | None = None) -> list[dict[str, Any]]:
    """Filtre sans modifier la banque source."""
    result = questions
    if topic:
        needle = topic.casefold()
        result = [q for q in result if needle in q.get("topic", "").casefold()]
    if difficulty:
        needle = difficulty.casefold()
        result = [q for q in result if q.get("difficulty", "").casefold() == needle]
    return result
