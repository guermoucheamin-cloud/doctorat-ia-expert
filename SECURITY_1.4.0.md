# Contrôles de sécurité et limites — version 1.4.0

## Ce que cette version vérifie automatiquement

- Les banques JSON sont validées plus strictement : identifiant, thème et énoncé non vides ; 2 à 4 choix A-D ; textes de choix non vides ; réponse appartenant aux choix ; explication et difficulté valides lorsqu'elles existent.
- La CI compile les modules Python et exécute les tests unitaires.
- Des tests statiques contrôlent la cohérence de version, l'absence de clé Supabase secrète dans le navigateur, les règles RLS de la boîte à idées et l'échappement HTML des suggestions affichées.
- Le schéma conserve la progression et les historiques existants. Aucune migration destructive n'est introduite.

## Actions d'administration à effectuer séparément

1. Dans GitHub, activer la protection de `main` : exiger une pull request, exiger le contrôle « Python tests / test », interdire les force-push et la suppression de la branche.
2. Vérifier les sauvegardes Supabase et tester une restauration avant toute évolution du schéma.
3. Vérifier dans Supabase que RLS reste activé sur `candidate_progress`, `admin_users` et `suggestion_box`.
4. Ne jamais ajouter une clé `service_role` ou `secret` dans `index.html`.

## Limites connues

- GitHub Pages sert une application statique : la clé publishable Supabase est visible par conception. La sécurité des données repose sur RLS.
- La boîte à idées est limitée à 30 caractères et sa lecture est réservée aux administrateurs. Cette version n'implémente pas de limitation anti-spam côté serveur ni de CAPTCHA ; une limite côté navigateur seule ne constituerait pas une protection fiable.
- La synchronisation reste manuelle et la restauration remplace les données locales après confirmation. Elle ne fusionne pas les historiques de plusieurs appareils.
- L'adaptation reste fondée sur des règles heuristiques ; aucune API de modèle d'IA générative n'est ajoutée dans cette livraison.

## Conservation des données

La clé de stockage locale existante est volontairement inchangée. Les tables Supabase et les politiques d'accès existantes ne sont pas supprimées ni recréées par cette version.
