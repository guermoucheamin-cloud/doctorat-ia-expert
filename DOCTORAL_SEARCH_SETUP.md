# Mise en service — Bibliothèque nationale des sujets de doctorat (v1.6.0)

Cette évolution ajoute un bouton **Sujet de Doctorat** à l'accueil. La recherche interroge Brave Search en français et en arabe, y compris les pages universitaires, les PDF et les publications communautaires accessibles publiquement.

## Sécurité et limites

- La clé Brave est stockée dans les secrets Supabase, jamais dans `index.html`.
- La fonction exige une session candidat Supabase valide.
- La limite est de 5 recherches par compte et par jour (4 requêtes Brave par recherche).
- Les résultats sont des liens et extraits indexés par Brave ; ils ne garantissent pas l'exhaustivité, ni l'authenticité du document.
- La mention « institutionnelle possible » est une classification automatique du domaine, pas une validation officielle du sujet.
- Les documents restent hébergés par leurs éditeurs. Respecter leurs droits d'accès et de diffusion.

## Étape 1 — Créer une clé Brave

1. Ouvrir https://api-dashboard.search.brave.com/
2. Créer/activer un compte et choisir le plan Search.
3. Créer une clé API dédiée à l'application.
4. Ne jamais coller cette clé dans GitHub, dans le HTML ou dans une conversation publique.

Le tarif affiché par Brave au moment de la préparation est de 5 USD / 1 000 requêtes, avec 5 USD de crédits mensuels inclus ; un moyen de paiement est requis pour activer le plan. Vérifier le tarif dans le tableau de bord Brave avant utilisation.

## Étape 2 — Ajouter le secret dans Supabase

Dans Supabase Dashboard → Edge Functions → Secrets, ajouter :

- Nom : `BRAVE_SEARCH_API_KEY`
- Valeur : la clé créée dans Brave.

Les variables `SUPABASE_URL`, `SUPABASE_ANON_KEY` et `SUPABASE_SERVICE_ROLE_KEY` sont fournies à l'environnement Edge Functions par Supabase. Ne pas les placer dans le code navigateur.

## Étape 3 — Créer la limite de recherches

Dans Supabase → SQL Editor, ouvrir le fichier `supabase/doctoral_search_quota.sql` du dépôt et exécuter son contenu.

Cette opération est additive : elle crée uniquement une nouvelle table de comptage et une fonction SQL. Elle ne supprime ni ne modifie les tables de progression, comptes ou suggestions existantes.

## Étape 4 — Déployer la fonction Edge

Depuis la racine du dépôt, avec Supabase CLI lié au projet :

```bash
supabase functions deploy doctoral-subject-search
```

Vérifier que la vérification JWT est activée pour cette fonction (ne pas utiliser `--no-verify-jwt`).

## Étape 5 — Tester

1. Ouvrir la branche de fonctionnalité et déployer son `index.html` sur un environnement de prévisualisation, ou fusionner la Pull Request après revue.
2. Se connecter avec un compte candidat.
3. Accueil → **Sujet de Doctorat**.
4. Choisir une filière, saisir un module, puis lancer la recherche.
5. Vérifier que les résultats affichent un titre, un domaine, un extrait et un lien externe.

En cas de quota atteint, le serveur répond HTTP 429. En cas de secret manquant ou de script SQL non exécuté, la fonction renvoie une erreur explicite.

## Protection des données existantes

Aucune table existante n'est recréée. Aucune donnée de candidat, session, suggestion ou historique n'est modifiée. La mise en production reste conditionnée à l'ajout du secret Brave, à l'exécution du SQL et au déploiement de la fonction Edge.
