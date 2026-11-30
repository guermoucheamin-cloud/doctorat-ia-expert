"""Construction et correction d'examens blancs sans répétition."""
from __future__ import annotations
import random
import uuid
from typing import Any
from src.evaluation import calculate_score, performance_level
from src.question_bank import load_bank
from src.progress import ProgressStore

SUPPORTED_LENGTHS = (30, 60, 100)

class MockExam:
    def __init__(self, track: str = "all", question_count: int = 30,
                 bank: list[dict[str, Any]] | None = None, seed: int | None = None,
                 progress_store: ProgressStore | None = None):
        if question_count not in SUPPORTED_LENGTHS:
            raise ValueError("La durée doit être de 30, 60 ou 100 questions.")
        self.track = track
        self.session_id = str(uuid.uuid4())
        self.progress_store = progress_store
        self.bank = list(bank if bank is not None else load_bank(track))
        if question_count > len(self.bank):
            raise ValueError(
                f"Banque insuffisante : {len(self.bank)} questions disponibles pour {question_count} demandées. "
                "Ajoutez des questions validées avant de lancer cet examen."
            )
        self.rng = random.Random(seed)
        self.questions = self.rng.sample(self.bank, question_count)
        self.answers: dict[str, str] = {}
        if self.progress_store is not None:
            self.progress_store.start_session(self.session_id, track)

    def public_questions(self) -> list[dict[str, Any]]:
        return [{k: v for k, v in q.items() if k not in {"answer", "explanation"}}
                for q in self.questions]

    def submit(self, question_id: str, choice: str) -> None:
        question = next((q for q in self.questions if q["id"] == question_id), None)
        if question is None:
            raise KeyError(f"Question inconnue dans cet examen : {question_id}")
        if choice not in question["choices"]:
            raise ValueError("Choix invalide.")
        self.answers[question_id] = choice
        if self.progress_store is not None:
            self.progress_store.record_answer(self.session_id, {
                "id": question_id, "topic": question["topic"],
                "difficulty": question.get("difficulty", "examen"),
                "choice": choice, "expected": question["answer"],
                "correct": choice == question["answer"]
            })
            if len(self.answers) == len(self.questions):
                self.progress_store.finish_session(self.session_id)

    def grade(self) -> dict[str, Any]:
        if len(self.answers) != len(self.questions):
            raise ValueError(f"Examen incomplet : {len(self.answers)}/{len(self.questions)} réponses.")
        details = []
        for q in self.questions:
            choice = self.answers[q["id"]]
            details.append({"id": q["id"], "topic": q["topic"], "choice": choice,
                            "expected": q["answer"], "correct": choice == q["answer"],
                            "explanation": q.get("explanation", "")})
        correct = sum(item["correct"] for item in details)
        score = calculate_score(correct, len(details))
        return {"track": self.track, "total": len(details), "correct": correct,
                "score_20": score, "level": performance_level(score), "details": details}
