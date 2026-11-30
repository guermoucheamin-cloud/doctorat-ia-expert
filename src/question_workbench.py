"""Atelier de contrôle éditorial des questions avant intégration aux banques."""
from __future__ import annotations
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

STATUSES = ("draft", "reviewed", "approved")
TRACKS = ("ia", "ro", "communes")
DIFFICULTIES = ("débutant", "intermédiaire", "avancé", "doctoral")
CHOICES = ("A", "B", "C", "D")


def _normalise(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def validate_candidate(question: dict[str, Any]) -> list[str]:
    """Retourne les défauts bloquants détectables automatiquement."""
    errors: list[str] = []
    required = ("id", "track", "topic", "prompt", "difficulty", "choices", "answer", "explanation")
    for field in required:
        if field not in question:
            errors.append(f"Champ obligatoire absent : {field}.")
    if errors:
        return errors
    if question["track"] not in TRACKS:
        errors.append("track doit être 'ia', 'ro' ou 'communes'.")
    if question["difficulty"] not in DIFFICULTIES:
        errors.append("Niveau de difficulté inconnu.")
    for field in ("id", "topic", "prompt", "explanation"):
        if not isinstance(question[field], str) or not question[field].strip():
            errors.append(f"{field} doit être une chaîne non vide.")
    choices = question["choices"]
    if not isinstance(choices, dict) or tuple(choices.keys()) != CHOICES:
        errors.append("choices doit contenir exactement A, B, C et D dans cet ordre.")
    elif any(not isinstance(v, str) or not v.strip() for v in choices.values()):
        errors.append("Chaque proposition doit être une chaîne non vide.")
    elif len({_normalise(v) for v in choices.values()}) != 4:
        errors.append("Les quatre propositions doivent être distinctes.")
    if isinstance(choices, dict) and question["answer"] not in choices:
        errors.append("answer doit désigner une clé de choices.")
    if question.get("answer") not in CHOICES:
        errors.append("answer doit être A, B, C ou D.")
    return errors


class QuestionWorkbench:
    """Cycle draft -> reviewed -> approved et publication contrôlée."""

    def __init__(self, bank_dir: str | Path):
        self.bank_dir = Path(bank_dir)

    def _existing(self, track: str) -> list[dict[str, Any]]:
        filename = {"ia": "questions_ia.json", "ro": "questions_ro.json",
                    "communes": "questions_communes.json"}[track]
        path = self.bank_dir / filename
        if not path.exists():
            return []
        payload = json.loads(path.read_text(encoding="utf-8"))
        return payload.get("questions", [])

    def inspect(self, question: dict[str, Any]) -> dict[str, Any]:
        errors = validate_candidate(question)
        warnings: list[str] = []
        if not errors:
            existing = self._existing(question["track"])
            if any(q.get("id") == question["id"] for q in existing):
                errors.append("Identifiant déjà présent dans la banque.")
            prompt = _normalise(question["prompt"])
            if any(_normalise(q.get("prompt", "")) == prompt for q in existing):
                errors.append("Énoncé identique à une question déjà publiée.")
            if len(prompt.split()) < 8:
                warnings.append("Énoncé court : vérifier que le contexte et les hypothèses sont suffisants.")
            if len(_normalise(question["explanation"]).split()) < 8:
                warnings.append("Justification courte : vérifier qu'elle explique réellement la réponse.")
        return {"valid": not errors, "errors": errors, "warnings": warnings}

    def review(self, question: dict[str, Any]) -> dict[str, Any]:
        """Marque reviewed après validation structurelle ; la revue scientifique reste humaine."""
        result = self.inspect(question)
        if not result["valid"]:
            raise ValueError("Question non recevable : " + " ".join(result["errors"]))
        reviewed = dict(question)
        reviewed["status"] = "reviewed"
        return reviewed

    def approve(self, question: dict[str, Any], reviewer: str) -> dict[str, Any]:
        if question.get("status") != "reviewed":
            raise ValueError("Seule une question au statut 'reviewed' peut être approuvée.")
        if not isinstance(reviewer, str) or not reviewer.strip():
            raise ValueError("Le nom ou identifiant du relecteur est obligatoire.")
        result = self.inspect(question)
        if not result["valid"]:
            raise ValueError("Question non recevable : " + " ".join(result["errors"]))
        approved = dict(question)
        approved.update(status="approved", reviewed_by=reviewer.strip())
        return approved

    def publish(self, question: dict[str, Any]) -> Path:
        """Ajoute une question approuvée à sa banque JSON, sans écraser l'existant."""
        if question.get("status") != "approved" or not question.get("reviewed_by"):
            raise ValueError("Publication refusée : approbation humaine requise.")
        result = self.inspect(question)
        if not result["valid"]:
            raise ValueError("Question non publiable : " + " ".join(result["errors"]))
        track = question["track"]
        filename = {"ia": "questions_ia.json", "ro": "questions_ro.json",
                    "communes": "questions_communes.json"}[track]
        path = self.bank_dir / filename
        payload = json.loads(path.read_text(encoding="utf-8"))
        public_question = {k: v for k, v in question.items()
                           if k not in {"status", "reviewed_by"}}
        payload.setdefault("questions", []).append(public_question)
        payload["question_count"] = len(payload["questions"])
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
        return path
