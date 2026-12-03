# Configuration des comptes — Doctorat IA Expert 0.7.0

## Important

La version 0.7.0 conserve le mode libre. Les comptes en ligne et la synchronisation ne deviennent actifs qu'après configuration d'un projet Supabase. Aucun compte ni serveur n'est créé automatiquement par GitHub Pages.

## 1. Créer le projet Supabase

1. Crée un projet sur https://supabase.com/.
2. Dans **Project Settings → API**, récupère l'URL du projet et la clé publique **anon / publishable**.
3. N'utilise jamais la clé **service_role / secret** dans le navigateur.

## 2. Créer la table protégée

Dans **SQL Editor** de Supabase, exécute le contenu de [supabase/schema.sql](./supabase/schema.sql). La table utilise Row Level Security : un utilisateur ne peut lire ou modifier que la ligne dont le user_id correspond à son propre identifiant Auth.

## 3. Relier le site

Dans `index.html`, remplace les deux chaînes vides situées près du début du script :

- `SUPABASE_URL` : URL de ton projet.
- `SUPABASE_ANON_KEY` : clé publique anon/publishable.

Enregistre puis publie les changements sur GitHub Pages. La bibliothèque Supabase JS v2 est chargée depuis jsDelivr.

## 4. Utilisation

1. Ouvre la page web et crée un compte avec une adresse e-mail et un mot de passe d'au moins 8 caractères.
2. Confirme l'adresse e-mail si la confirmation est activée dans Supabase.
3. Connecte-toi.
4. Choisis **Synchroniser ma progression** pour envoyer les données locales au compte.
5. Sur un autre appareil, connecte-toi au même compte et choisis **Restaurer depuis le cloud**.

La restauration remplace les données locales après confirmation. Pour éviter d'écraser une sauvegarde plus récente, synchronise depuis l'appareil qui contient les données à conserver.

## Sécurité et limites

- Les mots de passe sont gérés par Supabase Auth, jamais enregistrés dans le stockage local de cette application.
- La clé publique anon/publishable est destinée à être exposée au navigateur ; la sécurité des données repose sur les politiques RLS du schéma SQL.
- Ne désactive pas RLS et ne publie jamais une clé service_role.
- La synchronisation est manuelle dans cette version ; elle ne fusionne pas automatiquement des historiques concurrents.
- Le profil local v0.6.0 reste conservé sur l'appareil. La première synchronisation envoie son contenu au compte connecté.
- Les données d'un compte sont stockées chez le fournisseur Supabase choisi par l'administrateur du projet.
