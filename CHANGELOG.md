# Journal des versions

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

Note : les fonctions cloud nécessitent un projet Supabase configuré. GitHub Pages reste utilisable en mode local sans configuration.

# Journal des versions

## 0.6.0 — 2 décembre 2026

- Refonte de la page d'accueil et tableau de bord candidat.
- Profil local persistant dans le navigateur.
- Modes entraînement, concours blanc, révision ciblée et concours mixte.
- Examens de 10 à 60 questions, chronomètre configurable.
- Adaptation heuristique de la difficulté et priorisation des thèmes.
- File de questions à revoir et export JSON de la progression.
- Correction complète affichée après le concours blanc.
- Conservation de l'URL GitHub Pages existante.

Limite : la progression reste locale au navigateur et n'est pas synchronisée entre appareils.
