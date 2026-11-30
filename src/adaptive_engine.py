"""Moteur de quiz adaptatif pour Doctorat IA Expert."""
from __future__ import annotations
import random
import uuid
from collections import defaultdict
from typing import Any
from src.evaluation import calculate_score, performance_level
from src.question_bank import load_bank
from src.progress import ProgressStore

DIFFICULTY_ORDER = ["débutant", "intermédiaire", "avancé", "doctoral"]

class AdaptiveQuiz:
    """Session séquentielle, sans répétition, avec adaptation après chaque réponse."""

    def __init__(self, track: str = "all", question_count: int = 10,
                 initial_difficulty: str = "intermédiaire",
                 bank: list[dict[str, Any]] | None = None,
                 seed: int | None = None,
                 progress_store: ProgressStore | None = None):
        if question_count <= 0:
            raise ValueError("question_count doit être positif.")
        if initial_difficulty not in DIFFICULTY_ORDER:
            raise ValueError(f"Difficulté invalide : {initial_difficulty}")
        self.track = track
        self.session_id = str(uuid.uuid4())
        self.progress_store = progress_store
        if self.progress_store is not None:
            self.progress_store.start_session(self.session_id, track)
        self.bank = list(bank if bank is not None else load_bank(track))
        self.rng = random.Random(seed)
        self.target_count = question_count
        self.difficulty = initial_difficulty
        self.asked_ids: set[str] = set()
        self.history: list[dict[str, Any]] = []
        self.topic_stats: dict[str, dict[str, int]] = defaultdict(lambda: {"correct": 0, "total": 0})
        self.current: dict[str, Any] | None = None
        self._recent: list[bool] = []

    @property
    def finished(self) -> bool:
        return len(self.history) >= self.target_count or not self._available()

    def _available(self) -> list[dict[str, Any]]:
        remaining = [q for q in self.bank if q["id"] not in self.asked_ids]
        exact = [q for q in remaining
                 if q.get("difficulty", "").casefold() == self.difficulty.casefold()]
        return exact or remaining

    def next_question(self) -> dict[str, Any] | None:
        """Retourne la prochaine question sans exposer answer ni explanation."""
        if self.current is not None:
            raise RuntimeError("Répondez à la question en cours avant de continuer.")
        if self.finished:
            return None
        candidates = self._available()
        if not candidates:
            return None
        # Priorité aux notions les moins maîtrisées, sans exclure les autres thèmes.
        weak_topics = sorted(
            self.topic_stats,
            key=lambda t: (self.topic_stats[t]["correct"] / self.topic_stats[t]["total"])
        )
        if weak_topics and self.rng.random() < 0.65:
            weakest = weak_topics[0]
            focused = [q for q in candidates if q["topic"] == weakest]
            if focused:
                candidates = focused
        self.current = self.rng.choice(candidates)
        self.asked_ids.add(self.current["id"])
        q = self.current
        return {k: v for k, v in q.items() if k not in {"answer", "explanation"}}

    def submit_answer(self, choice: str) -> dict[str, Any]:
        """Corrige la réponse, mémorise le résultat et ajuste la difficulté."""
        if self.current is None:
            raise RuntimeError("Aucune question active. Appelez next_question().")
        q = self.current
        if choice not in q["choices"]:
            raise ValueError("Choix invalide. Valeurs autorisées : " + ", ".join(q["choices"]))
        correct = choice == q["answer"]
        topic = q["topic"]
        self.topic_stats[topic]["total"] += 1
        self.topic_stats[topic]["correct"] += int(correct)
        history_item = {"id": q["id"], "topic": topic, "choice": choice,
                        "correct": correct, "difficulty": q.get("difficulty", self.difficulty)}
        self.history.append(history_item)
        if self.progress_store is not None:
            self.progress_store.record_answer(self.session_id, {**history_item, "expected": q["answer"]})
        self._recent.append(bool(correct))
        self._recent = self._recent[-3:]
        self._adapt()
        result = {"correct": bool(correct), "expected": q["answer"],
                  "explanation": q.get("explanation", "Aucune explication fournie."),
                  "topic": topic, "next_difficulty": self.difficulty,
                  "progress": f"{len(self.history)}/{self.target_count}"}
        self.current = None
        if self.progress_store is not None and self.finished:
            self.progress_store.finish_session(self.session_id)
        return result

    def _adapt(self) -> None:
        if len(self._recent) < 2:
            return
        accuracy = sum(self._recent) / len(self._recent)
        index = DIFFICULTY_ORDER.index(self.difficulty)
        if accuracy >= 0.80 and index < len(DIFFICULTY_ORDER) - 1:
            self.difficulty = DIFFICULTY_ORDER[index + 1]
        elif accuracy < 0.50 and index > 0:
            self.difficulty = DIFFICULTY_ORDER[index - 1]

    def report(self) -> dict[str, Any]:
        total = len(self.history)
        correct = sum(item["correct"] for item in self.history)
        score = calculate_score(correct, total) if total else 0.0
        topics = {}
        for topic, stats in self.topic_stats.items():
            topics[topic] = {"correct": stats["correct"], "total": stats["total"],
                             "accuracy": round(stats["correct"] / stats["total"], 3)}
        return {"track": self.track, "answered": total, "correct": correct,
                "score_20": score, "level": performance_level(score),
                "topic_diagnostics": topics, "next_difficulty": self.difficulty,
                "completed": self.finished}

    def run_exam(self) -> list[dict[str, Any]]:
        """Construit une sélection d'examen fixe, sans réponse dans les énoncés."""
        pool = list(self.bank)
        self.rng.shuffle(pool)
        selected = pool[:self.target_count]
        return [{k: v for k, v in q.items() if k not in {"answer", "explanation"}}
                for q in selected]
