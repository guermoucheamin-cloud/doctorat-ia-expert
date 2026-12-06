# Journal des versions

## 1.3.0 — 6 décembre 2026

- Ajout d'un programme de révision personnalisé sur 7 jours, construit à partir des statistiques par thème, des erreurs et du parcours sélectionné.
- Paramétrage facultatif de la date du concours et du temps quotidien disponible ; le programme est conservé dans le profil local et inclus dans la synchronisation/restauration Supabase.
- Tableau de bord candidat enrichi : meilleur résultat, moyenne des cinq dernières sessions et évolution des sept dernières sessions.
- Espace administrateur enrichi avec les cinq thèmes les moins maîtrisés parmi les profils synchronisés, sans élargir les droits d'accès : le contrôle du rôle et les politiques RLS restent requis.
- Ajout de neuf questions originales : trois en IA, trois en recherche opérationnelle et trois dans le socle commun.
- Correction de la réponse de la question MAP-002 : la variance de la somme de deux variables indépendantes est la somme de leurs variances.
- Banque web portée à 506 entrées : 115 IA, 115 RO, 113 socle commun et 163 disciplines complémentaires.
- Cache des banques actualisé en v=130.
- Correction de l'effacement local : seule la progression du profil actuellement actif est supprimée ; la sauvegarde cloud n'est pas supprimée.
- Conservation des clés de stockage existantes, de l'isolation invité/compte et du schéma Supabase : aucune migration SQL n'est requise.

Note pédagogique : la sélection adaptative et le programme de révision reposent sur des règles déterministes et les résultats enregistrés. Cette version n'intègre pas de service LLM externe et ne prétend pas fournir une évaluation psychométrique validée. Les nouvelles questions doivent être relues scientifiquement avant tout usage officiel.

## 1.1.0 — 5 décembre 2026

- Ajout d'un mode d'entraînement adaptatif qui priorise les thèmes les moins maîtrisés, sans abandonner les thèmes peu évalués.
- Enregistrement des tentatives et réussites par thème, avec horodatage de la dernière activité.
- Nouveau panneau de maîtrise des thèmes sur l'accueil, traduit en français, anglais et arabe.
- Synchronisation et restauration Supabase étendues aux statistiques par thème.
- Migration automatique et rétrocompatible des anciens profils candidats ; conservation de la clé de stockage locale existante.
- Correction immédiate dans le mode adaptatif et bilan de concours blanc plus explicite sur les réponses réussies et à revoir.
- Cache des banques actualisé en version 1.1.0 (v=110).
- Aucun changement du schéma SQL Supabase requis : les statistiques supplémentaires sont stockées dans le champ JSON payload existant.

Note : la banque conserve les 497 entrées de la version 1.0.0. Cette version améliore l'adaptation et le suivi sans présenter ces entrées comme de nouvelles questions.

## 1.0.0 — 5 décembre 2026

- Première version majeure de la plateforme web.
- Banque IA portée à 112 questions, RO à 112, socle commun à 110 et disciplines complémentaires à 163, soit 497 entrées.
- Ajout de questions originales sur validation croisée, fuite de données, calibration, RAG, dualité, optimisation robuste, programmation dynamique, ACID, TCP, OSPF, tests logiciels, systèmes et biologie moléculaire.
- Contrôle structurel des questions au chargement : identifiant, énoncé, quatre choix, réponse valide et explication.
- Formats de quiz étendus jusqu’à 100 questions, avec tirage sans répétition au sein d’une session.
- Cache des banques actualisé pour charger les fichiers de la version 1.0.0.
- Conservation de Supabase Auth, des profils candidats, de la synchronisation et des progressions locales.

Note qualité : les 497 entrées sont des questions disponibles, pas 497 concepts tous distincts. Les banques historiques contiennent encore des variantes proches de certains exercices numériques ; une revue scientifique et éditoriale complète reste recommandée avant usage comme examen officiel.

## 0.8.0 — 4 décembre 2026

- Finalisation du parcours de création de compte candidat avec Supabase Auth.
- Gestion du retour de confirmation d'e-mail et détection de session dans l'URL.
- Messages d'état plus précis pour inscription, connexion et synchronisation.
- Ajout de la récupération et de la modification du mot de passe.
- Synchronisation et restauration avec gestion explicite des erreurs RLS/table.
- Conservation du mode libre, de l'historique local et de l'URL GitHub Pages.
- Guide AUTH_SETUP.md actualisé avec les URL de redirection exactes et le dépannage.

Important : la configuration Supabase côté tableau de bord (URL autorisée, fournisseur Email et exécution du schéma SQL) doit être vérifiée dans le projet réel. Le déploiement GitHub ne peut pas modifier ces paramètres Supabase à distance.

## 0.7.0 — 3 décembre 2026

- Interface de création de compte et de connexion par e-mail.
- Authentification sécurisée via Supabase Auth après configuration.
- Synchronisation manuelle de la progression par utilisateur.
- Restauration explicite d’une sauvegarde cloud.
- Conservation du mode local et des données v0.6.0.
- Ajout du schéma SQL avec Row Level Security et du guide de configuration.

## 0.6.0 — 2 décembre 2026

- Refonte de la page d'accueil et tableau de bord candidat.
- Profil local persistant dans le navigateur.
- Modes entraînement, concours blanc, révision ciblée et concours mixte.
- Examens de 10 à 60 questions, chronomètre configurable.
- Adaptation heuristique de la difficulté et priorisation des thèmes.
- File de questions à revoir et export JSON de la progression.
- Correction complète affichée après le concours blanc.
