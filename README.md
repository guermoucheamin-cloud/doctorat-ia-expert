# Préparation Doctorale

Assistant pédagogique open-source pour préparer les concours de doctorat en **Intelligence Artificielle (IA)** et **Recherche Opérationnelle (RO)**.

  > Version web en préparation : `1.5.0` — assistant doctoral hybride (mode local + IA externe facultative), sur la branche `feature/v1.5.0-hybrid-ai`. La version publiée sur `main` reste `1.4.0` jusqu'à validation.
> Le moteur Python et les outils d'atelier de questions restent disponibles.

## Version web 1.3.0 — programme personnalisé et analyse des résultats

- Programme de révision sur 7 jours à partir des thèmes fragiles et des erreurs enregistrées.
- Date du concours facultative et choix du temps de travail quotidien.
- Programme conservé dans le profil local et intégré à la synchronisation/restauration Supabase.
- Tableau de bord candidat avec meilleur score, moyenne récente et évolution des sept dernières sessions.
- Espace administrateur : synthèse des thèmes à renforcer dans les profils synchronisés, sous réserve du rôle administrateur et des politiques RLS.
- Banque web enrichie de neuf questions : 115 IA, 115 RO, 113 socle commun et 163 disciplines complémentaires, soit 506 entrées.

Le programme et l'entraînement adaptatif sont fondés sur des règles pédagogiques et les résultats observés ; aucun service LLM externe n'est appelé par cette version. Les questions ajoutées nécessitent une relecture scientifique avant utilisation comme épreuve officielle. Aucune migration SQL n'est nécessaire pour cette mise à jour.


## Version web 1.1.0 — entraînement adaptatif et maîtrise par thème

- Nouveau mode « Entraînement adaptatif » : sélection prioritaire des thèmes dont le taux de réussite est le plus faible, tout en conservant les thèmes peu évalués dans la rotation.
- Suivi détaillé par thème : nombre de tentatives, réponses correctes et date de dernière activité.
- Statistiques de maîtrise visibles sur l'accueil, avec les thèmes à renforcer.
- Les statistiques par thème sont conservées dans le stockage local existant et incluses dans la synchronisation/restauration Supabase.
- Le schéma de progression est rétrocompatible : les anciens profils sans topicStats sont initialisés automatiquement, sans effacer l'historique.
- Le mode adaptatif fournit une correction après chaque réponse ; le concours blanc conserve la correction en fin d'épreuve et indique les réponses réussies/à revoir.
- Traduction des nouveaux éléments en français, anglais et arabe.
- Cache des banques actualisé en v=110 pour éviter de réutiliser les ressources de la version précédente.

Le moteur adaptatif utilise les résultats réellement observés par thème. Il s'agit d'une aide pédagogique indicative, pas d'une mesure psychométrique ni d'une garantie de réussite. La banque reste celle de la version 1.0.0 (497 entrées) : cette livraison améliore le moteur et le suivi, sans prétendre avoir ajouté 497 nouvelles questions.
## Objectifs

- Proposer des cours, QCM, exercices et examens blancs de niveau avancé.
- Couvrir les parcours IA et RO ainsi qu'un socle scientifique commun.
- Corriger les réponses avec explications et noter sur 20.
- Adapter la difficulté et cibler les thèmes fragiles.
- Conserver les sessions et réponses dans une base SQLite locale.
- Produire des diagnostics par thème et exporter les résultats en JSON ou CSV.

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
│   ├── questions_communes.json
│   └── progress.db             # créé localement à la première utilisation
├── src/
│   ├── evaluation.py
│   ├── quiz_generator.py
│   ├── question_bank.py
│   ├── adaptive_engine.py
│   ├── progress.py
│   └── exam.py
└── tests/
```

## Installation et tests

Python 3.10 ou supérieur. Le moteur utilise uniquement la bibliothèque standard.

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
.venv\\Scripts\\Activate.ps1

python -m unittest discover -s tests -v
```

Les tests sont également lancés automatiquement par GitHub Actions à chaque push sur `main` et à chaque pull request vers `main`.

## Quiz adaptatif avec historique persistant

```python
from src.adaptive_engine import AdaptiveQuiz
from src.progress import ProgressStore

store = ProgressStore("data/progress.db")
quiz = AdaptiveQuiz(
    track="ia", question_count=10,
    initial_difficulty="intermédiaire",
    progress_store=store,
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
    print(correction["correct"], correction["explanation"])

print(quiz.report())
print(store.topic_diagnostics(track="ia"))
```

Les réponses sont enregistrées après chaque correction. Une session est marquée terminée lorsque le nombre demandé de questions est atteint ou que la banque disponible est épuisée. La base reste locale à la machine où le programme est exécuté ; elle n'est pas synchronisée automatiquement avec GitHub ou ChatGPT.

## Examens blancs

```python
from src.exam import MockExam
from src.progress import ProgressStore

store = ProgressStore("data/progress.db")
exam = MockExam(track="all", question_count=30, progress_store=store)
for question in exam.public_questions():
    print(question["id"], question["prompt"], question["choices"])
    # Après la réponse du candidat :
    # exam.submit(question["id"], "B")

# Après avoir répondu à toutes les questions :
# print(exam.grade())
```

Les formats proposés sont 30, 60 ou 100 questions. **La banque actuelle contient 300 questions au total (100 en IA, 100 en RO et 100 dans le socle commun)** : seul l'examen de 30 questions est donc réalisable pour le moment. Les formats 60 et 100 seront activés dès que les banques auront suffisamment de questions distinctes pour éviter les répétitions.

La correction fournit la note sur 20, l'appréciation et le détail des réponses avec justification. Les résultats des examens peuvent aussi être enregistrés dans SQLite.

## Historique et export

```python
from src.progress import ProgressStore

store = ProgressStore("data/progress.db")
print(store.sessions())                         # sessions récentes
print(store.topic_diagnostics())                # thèmes les plus fragiles
store.export_json("exports/progression.json")
store.export_csv("exports/reponses.csv")
```

## Adaptation pédagogique

- Montée d'un niveau lorsque les dernières réponses indiquent une maîtrise élevée.
- Baisse d'un niveau lorsque les réponses récentes révèlent une difficulté.
- Priorité aux thèmes présentant le taux de réussite le plus faible.
- Pas de répétition d'une même question au cours d'une session.
- Niveaux : `débutant`, `intermédiaire`, `avancé`, `doctoral`.

L'adaptation actuelle est heuristique et indicative ; elle ne constitue pas une mesure psychométrique validée.

## Limites et qualité scientifique

Les banques sont des séries initiales d'entraînement. Elles doivent être enrichies, relues scientifiquement et accompagnées de références fiables. Les questions générées ou ajoutées doivent être contrôlées avant d'être utilisées dans une évaluation de préparation.

Le suivi SQLite est local et n'est pas chiffré par défaut : ne pas y enregistrer de données personnelles sensibles. Le dépôt ne contient pas la base de progression locale.

## Utiliser le Skill

Le fichier `SKILL.md` décrit le comportement pédagogique attendu. Sa présence dans GitHub ne l'installe pas automatiquement dans ChatGPT.

## Avertissement

Cet outil est un support d'entraînement. Il ne garantit pas la réussite à un concours et ne remplace ni les programmes officiels ni les documents des établissements organisateurs.


## Nouveautés v0.4.0 : atelier de questions

Le module `QuestionWorkbench` contrôle les questions candidates avant leur ajout à une banque : validation des champs, choix A-D, réponse et justification ; détection des identifiants et énoncés déjà publiés ; cycle éditorial `draft` → `reviewed` → `approved` ; publication uniquement après approbation humaine.

Exemple d'utilisation :

```python
from src.question_workbench import QuestionWorkbench
workbench = QuestionWorkbench("data")
reviewed = workbench.review(candidate)
approved = workbench.approve(reviewed, reviewer="nom-du-relecteur")
workbench.publish(approved)
```

Le contrôle automatique détecte des défauts de structure et des doublons simples ; il ne prouve pas la justesse scientifique. La relecture par une personne compétente reste obligatoire. Cette version ne prétend pas générer seule des questions doctorales avec un LLM : elle fournit un pipeline sûr pour contrôler et intégrer des questions rédigées ou générées par un service externe.

### Couverture et plan de révision

`coverage_report` compte les questions par thème et par parcours. `build_revision_plan` classe les thèmes selon les résultats observés. Il ne déduit rien sur les thèmes qui n'ont pas encore été évalués.


## Propriété intellectuelle

Copyright © 2026 Amine Guermouche. Tous droits réservés.

Les contenus originaux de ce dépôt sont protégés. Aucune autorisation de copie,
d'adaptation, de redistribution ou d'exploitation commerciale n'est accordée
sans accord écrit préalable du titulaire des droits. Consultez [COPYRIGHT.md](./COPYRIGHT.md)
et [LICENSE](./LICENSE) avant toute réutilisation.


## Nouveautés v0.6.0 — plateforme web adaptative

La page GitHub Pages `index.html` a été mise à niveau sans changer son adresse publique.

- Profil candidat local avec sauvegarde dans le navigateur.
- Tableau de bord : sessions, taux de réussite, questions traitées et thème à renforcer.
- Quatre modes de session : entraînement corrigé, concours blanc, révision ciblée et concours mixte.
- Formats de 10, 20, 30, 40 ou 60 questions et chronomètre configurable.
- Adaptation indicative de la difficulté selon les résultats et les séries de réponses.
- Questions ratées ajoutées à une file de révision.
- Correction détaillée à la fin du concours blanc.
- Export des résultats au format JSON.

**Limite importante :** les données du profil sont stockées dans le navigateur et sur l'appareil utilisé. Elles ne sont pas synchronisées entre plusieurs appareils et ne constituent pas un compte en ligne. L'adaptation est pédagogique et heuristique, non une mesure psychométrique validée.

La banque web contient actuellement 100 questions IA, 100 questions RO et 100 questions du socle commun. Les examens peuvent donc proposer jusqu'à 60 questions sans répétition dans une même session.


## Nouveautés v0.8.0 — comptes candidats finalisés

- Retour de confirmation d'e-mail géré dans l'application GitHub Pages.
- Session Supabase persistante et détection des jetons de confirmation dans l'URL.
- Inscription et connexion avec messages d'état détaillés.
- Récupération du mot de passe par e-mail et définition d'un nouveau mot de passe.
- Synchronisation et restauration avec messages d'erreur orientant vers la table et les règles RLS.
- Guide de configuration actualisé : URL de site, URL de redirection, fournisseur Email et dépannage du message « non connecté ».

**Action requise dans Supabase :** vérifier que `https://guermoucheamin-cloud.github.io/doctorat-ia-expert/` figure dans **Authentication → URL Configuration → Redirect URLs**, que le fournisseur Email est activé et que `supabase/schema.sql` a été exécuté. Ces paramètres du tableau de bord Supabase ne peuvent pas être modifiés par un commit GitHub.

## Nouveautés v0.7.0 — comptes et synchronisation cloud

- Authentification par e-mail et mot de passe via Supabase Auth, après configuration.
- Sauvegarde de la progression dans une table privée par utilisateur.
- Synchronisation manuelle entre appareils et restauration explicite.
- Mode libre/local conservé sans configuration cloud.
- Données locales v0.6.0 conservées : la clé de stockage du navigateur reste inchangée.

**Configuration requise :** renseigner l’URL Supabase et la clé publique anon/publishable dans `index.html`, puis appliquer `supabase/schema.sql`. Ne jamais placer une clé `service_role` dans le navigateur. Sans cette configuration, le site reste utilisable en mode local. Voir [AUTH_SETUP.md](./AUTH_SETUP.md).


## Version web 1.0.0 (historique)

La version web propose désormais 497 questions enregistrées : 112 en IA, 112 en recherche opérationnelle, 110 dans le socle scientifique commun et 163 dans les disciplines complémentaires. Le moteur valide la structure des questions au chargement et permet des sessions jusqu’à 100 questions. Certaines banques historiques conservent des variantes proches ; les statistiques de volume ne doivent donc pas être interprétées comme un nombre équivalent de notions distinctes.


## Version web 1.5.0 — assistant doctoral à architecture hybride

Cette version est préparée sur la branche `feature/v1.5.0-hybrid-ai` et n'est pas encore publiée sur `main`.

- Assistant pédagogique local disponible sans compte et sans service IA externe.
- Tuteur IA externe facultatif via une Supabase Edge Function ; la clé fournisseur reste côté serveur.
- Repli automatique vers le mode local si le service externe n'est pas activé ou devient indisponible.
- Personnalisation à partir du parcours et d'un résumé des thèmes à renforcer.
- Les échanges avec le tuteur ne sont pas ajoutés à l'historique de progression.
- Limitation serveur à 15 requêtes IA par compte et par jour ; modèle par défaut `gpt-4o-mini`.
- Migration SQL strictement additive pour le quota : aucune suppression ou modification des comptes, progressions, historiques, rôles administrateur ou suggestions.

Voir [AI_V1_5_SETUP.md](./AI_V1_5_SETUP.md) pour l'activation Supabase, les secrets à configurer et la procédure de validation. L'IA externe reste désactivée tant que la fonction Edge et le secret `OPENAI_API_KEY` ne sont pas configurés.
