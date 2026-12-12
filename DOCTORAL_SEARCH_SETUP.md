# Mise en service — Recherche de sujets de doctorat (v1.6.0)

Le bouton **Sujet de Doctorat** permet de rechercher des sujets publiquement accessibles sur le Web, en français et en arabe : sites universitaires, PDF indexés, publications d'enseignants et partages de candidats.

## Sécurité et limites

- La clé Tavily est conservée uniquement dans les secrets Supabase, jamais dans GitHub ni dans le code HTML.
- La fonction exige une session candidat Supabase valide.
- La limite applicative est de 5 recherches par compte et par jour.
- Chaque recherche lance 4 requêtes Tavily (français et arabe). Le quota gratuit est partagé par tous les utilisateurs du compte Tavily.
- Les résultats sont des liens et extraits indexés ; ils ne garantissent ni l'exhaustivité ni l'authenticité du document.
- « Source institutionnelle possible » est une classification automatique du domaine, pas une validation officielle.
- Les documents restent hébergés par leurs éditeurs.

## Étape 1 — Clé Tavily

Créer une clé depuis https://app.tavily.com/ (ou le tableau de bord Tavily). Ne jamais coller cette clé dans GitHub, dans le HTML ou dans une conversation.

## Étape 2 — Ajouter le secret dans Supabase

Dans Supabase Dashboard → Edge Functions → Secrets, ajouter :

- **Name** : `TAVILY_API_KEY`
- **Value** : ta clé Tavily

Les variables `SUPABASE_URL`, `SUPABASE_ANON_KEY` et `SUPABASE_SERVICE_ROLE_KEY` sont utilisées côté serveur. Ne jamais exposer la clé service_role dans le navigateur.

## Étape 3 — Initialiser le quota

Dans Supabase → SQL Editor, ouvrir `supabase/doctoral_search_quota.sql` dans la branche de fonctionnalité et exécuter son contenu.

Cette opération est additive : elle crée uniquement la table de comptage et la fonction SQL nécessaires au quota. Elle ne supprime ni ne modifie les tables existantes de progression, comptes ou suggestions.

## Étape 4 — Déployer la fonction Edge

Depuis la racine du dépôt, avec Supabase CLI lié au projet :

```bash
supabase functions deploy doctoral-subject-search
```

Vérifier que la vérification JWT est activée (ne pas utiliser `--no-verify-jwt`).

## Étape 5 — Tester

1. Prévisualiser/déployer la branche de fonctionnalité ou fusionner la Pull Request après revue.
2. Se connecter avec un compte candidat.
3. Ouvrir **Sujet de Doctorat**, choisir une filière et saisir un module.
4. Vérifier les titres, extraits, domaines et liens externes.

En cas de quota Tavily atteint, le serveur renvoie une erreur de quota. Si le secret ou le script SQL manque, la fonction renvoie une erreur explicite.

## Préservation des données

Aucune table existante n'est recréée et aucune donnée de candidat, progression, compte ou suggestion n'est modifiée. La mise en production nécessite le secret Tavily, le script SQL et le déploiement de la fonction Edge.
