# Doctorat IA Expert

Assistant pédagogique open-source pour préparer les concours de doctorat en **Intelligence Artificielle (IA)** et **Recherche Opérationnelle (RO)**.

> Version initiale : `0.1.0` — prototype pédagogique, non affilié à une université.

## Objectifs

- Proposer des cours, QCM, exercices et examens blancs de niveau avancé.
- Couvrir les parcours IA et RO ainsi qu'un socle scientifique commun.
- Corriger les réponses avec explications.
- Évaluer les résultats sur 20 et identifier les notions à retravailler.
- Favoriser le raisonnement scientifique plutôt que la mémorisation.

## Parcours

### Intelligence artificielle
Machine Learning, apprentissage supervisé et non supervisé, arbres de décision, SVM, KNN, clustering, Data Mining, PCA, réseaux de neurones, Deep Learning, Transformers, LLM, IA générative et apprentissage par renforcement.

### Recherche opérationnelle
Programmation linéaire, simplexe, dualité, optimisation combinatoire, graphes, plus courts chemins, voyageur de commerce, ordonnancement, programmation dynamique, optimisation multicritère et métaheuristiques.

### Socle commun
Algorithmique, structures de données, complexité, classes P et NP, réductions, algèbre linéaire, probabilités, statistiques et méthodes numériques.

## Structure

```text
doctorat-ia-expert/
├── SKILL.md
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── evaluation.py
│   └── quiz_generator.py
└── tests/
    ├── __init__.py
    └── test_evaluation.py
```

## Démarrage

Python 3.10 ou supérieur recommandé.

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Exemple d'utilisation :

```python
from src.evaluation import calculate_score

score = calculate_score(correct=15, total=20)
print(f"Résultat : {score:.1f}/20")
```

## Utiliser le Skill

Le fichier [`SKILL.md`](SKILL.md) contient les instructions de comportement de l'assistant. Il est conçu comme une base portable à adapter à l'environnement d'agents ou de Skills utilisé. La présence de ce fichier dans un dépôt GitHub ne l'installe pas automatiquement dans ChatGPT.

## Feuille de route

- [x] Définir les deux parcours et le socle commun.
- [x] Ajouter une première fonction de notation.
- [x] Définir un format de QCM simple.
- [ ] Ajouter un suivi de progression persistant et exportable.
- [ ] Ajouter des banques de questions validées et sourcées.
- [ ] Ajouter des examens blancs configurables.
- [ ] Ajouter des tests et contrôles de qualité plus complets.

## Contributions

Les contributions sont les bienvenues : corrections scientifiques, nouvelles questions originales, exercices, traductions et améliorations du code. Toute question doit être accompagnée de sa réponse justifiée et, lorsque pertinent, d'une référence vérifiable.

## Avertissement

Ce projet est un outil d'entraînement. Il ne garantit pas la réussite à un concours et ne remplace ni les programmes officiels ni les documents des établissements organisateurs.
