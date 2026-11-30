# Doctorat IA Expert

Assistant pédagogique open-source pour préparer les concours de doctorat en **Intelligence Artificielle (IA)** et **Recherche Opérationnelle (RO)**.

> Version : `0.2.0` — moteur adaptatif initial, prototype pédagogique non affilié à une université.

## Objectifs

- Proposer des cours, QCM, exercices et examens blancs de niveau avancé.
- Couvrir les parcours IA et RO ainsi qu'un socle scientifique commun.
- Corriger les réponses avec explications.
- Évaluer les résultats sur 20 et identifier les notions à retravailler.
- Adapter la difficulté selon les trois dernières réponses.
- Éviter les répétitions au cours d'une même session.
- Favoriser le raisonnement scientifique plutôt que la mémorisation.

## Parcours

- **IA** : Machine Learning, arbres de décision, SVM, clustering, PCA, réseaux de neurones, Deep Learning, Transformers, LLM et IA générative.
- **RO** : programmation linéaire, simplexe, dualité, optimisation combinatoire, graphes, ordonnancement, programmation dynamique et métaheuristiques.
- **Socle commun** : algorithmique, complexité, classes P et NP, réductions, algèbre linéaire, probabilités, statistiques et méthodes numériques.

## Structure

```text
doctorat-ia-expert/
├── data/
│   ├── questions_ia.json
│   ├── questions_ro.json
│   └── questions_communes.json
├── src/
│   ├── evaluation.py
│   ├── quiz_generator.py
│   ├── question_bank.py
│   └── adaptive_engine.py
└── tests/
    ├── test_evaluation.py
    └── test_adaptive_engine.py
```

## Démarrage

Python 3.10 ou supérieur recommandé. Aucune dépendance externe n'est nécessaire pour le moteur de quiz.

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
.venv\\Scripts\\Activate.ps1

python -m unittest discover -s tests -v
```

## Utiliser le moteur adaptatif

Exemple pour démarrer un quiz IA de 10 questions :

```python
from src.adaptive_engine import AdaptiveQuiz

quiz = AdaptiveQuiz(
    track="ia",                 # "ia", "ro", "communes" ou "all"
    question_count=10,
    initial_difficulty="intermédiaire",
)

while not quiz.finished:
    question = quiz.next_question()
    if question is None:
        break

    print(question["prompt"])
    for key, value in question["choices"].items():
        print(f"{key}. {value}")

    answer = input("Votre réponse : ").strip().upper()
    correction = quiz.submit_answer(answer)
    print("Correct !" if correction["correct"] else
          f"Incorrect. Réponse attendue : {correction['expected']}")
    print(correction["explanation"])
    print("Difficulté suivante :", correction["next_difficulty"])

print(quiz.report())
```

### Logique adaptative

- Deux ou trois bonnes réponses récentes avec une réussite d'au moins 80 % : montée d'un niveau.
- Réussite récente inférieure à 50 % : baisse d'un niveau.
- Entre les deux : maintien du niveau.
- Les notions où les résultats sont les plus faibles peuvent être davantage ciblées.
- Une question déjà posée n'est pas reposée dans la même session.

Niveaux reconnus : `débutant`, `intermédiaire`, `avancé`, `doctoral`. Si la banque ne contient aucune question au niveau demandé, le moteur utilise les questions restantes disponibles.

### Rapport

`quiz.report()` retourne le parcours, le nombre de réponses, le nombre de bonnes réponses, la note sur 20, une appréciation indicative et un diagnostic par thème.

## Limites actuelles et prochaines évolutions

- Le suivi des résultats est conservé en mémoire pendant la session ; l'export et la reprise entre sessions restent à développer.
- Les banques actuelles sont des premières séries d'entraînement ; elles doivent être enrichies, relues scientifiquement et accompagnées de références.
- L'adaptation est une règle heuristique simple, pas encore un modèle psychométrique calibré.
- Les examens blancs chronométrés et les rapports exportables sont prévus dans une prochaine version.

## Utiliser le Skill

Le fichier `SKILL.md` décrit le comportement pédagogique attendu de l'assistant. Sa présence dans GitHub ne l'installe pas automatiquement dans ChatGPT.

## Avertissement

Cet outil est un support d'entraînement. Il ne garantit pas la réussite à un concours et ne remplace ni les programmes officiels ni les documents des établissements organisateurs.
