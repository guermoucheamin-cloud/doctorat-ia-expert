# Configuration des comptes et administrateurs — Doctorat IA Expert 0.9.0

## Projet Supabase déjà associé

- Project URL : `https://qrnxtotodxewqlfglxqb.supabase.co`
- Clé publique : publishable key (intégrée à la page web)

La clé publishable peut être exposée dans le navigateur. **Ne jamais utiliser une clé `service_role` ou `secret` dans GitHub Pages.**

## 1. Vérifier l'authentification par e-mail

Dans le tableau de bord Supabase :

1. Ouvrir **Authentication → Providers → Email** et vérifier que le fournisseur Email est activé.
2. Choisir si la confirmation d'adresse e-mail est obligatoire. Elle est recommandée.
3. Dans **Authentication → URL Configuration** :
   - définir le **Site URL** sur `https://guermoucheamin-cloud.github.io/doctorat-ia-expert/`
   - ajouter cette même adresse dans **Redirect URLs**.
4. Vérifier que le modèle d'e-mail de confirmation utilise le lien Supabase prévu, généralement `{{ .ConfirmationURL }}`.

Le lien de confirmation doit revenir sur la page GitHub Pages du projet. Le site traite ensuite la session renvoyée par Supabase.

## 2. Vérifier les tables et la sécurité RLS

Dans **SQL Editor**, exécuter le contenu de [supabase/schema.sql](./supabase/schema.sql) si cela n'a pas déjà été fait.

La table `public.candidate_progress` contient une ligne par compte Auth. Les candidats ne peuvent lire et modifier que leur propre progression. La table `public.admin_users` contient la liste d'autorisation des administrateurs ; un utilisateur ne peut consulter que sa propre ligne de rôle depuis l'application. Une politique distincte autorise les administrateurs à lire les progressions des candidats. Les rôles ne peuvent être attribués que depuis le SQL Editor Supabase.

Ne désactivez pas RLS. Ne donnez jamais accès à la table au rôle `anon`.

## 3. Créer et confirmer un compte

1. Ouvrir [Doctorat IA Expert](https://guermoucheamin-cloud.github.io/doctorat-ia-expert/).
2. Saisir une adresse e-mail et un mot de passe d'au moins 8 caractères.
3. Cliquer sur **Créer un compte**.
4. Ouvrir le message reçu et cliquer sur le lien de confirmation.
5. Vérifier le retour vers l'application. Si Supabase exige une connexion après confirmation, saisir à nouveau l'e-mail et le mot de passe puis cliquer sur **Se connecter**.

La version 0.9.0 conserve la détection de session dans l'URL de retour et ajoute un espace administrateur protégé par Supabase RLS.

## 4. Connexion et récupération du mot de passe

- **Se connecter** : authentification par e-mail et mot de passe avec Supabase Auth.
- **Mot de passe oublié ?** : saisir l'adresse e-mail puis demander un lien de récupération.
- À l'ouverture du lien, saisir un nouveau mot de passe (8 caractères minimum) dans le panneau qui apparaît.

## 5. Synchroniser les résultats

- Sur l'appareil contenant les résultats à conserver, se connecter puis choisir **Synchroniser ma progression**.
- Sur un autre appareil, se connecter au même compte et choisir **Restaurer depuis le cloud**.
- La restauration remplace les données locales après confirmation.

La synchronisation est manuelle et la restauration ne fusionne pas deux historiques. Avant une restauration, synchronisez d'abord l'appareil qui contient la version la plus récente des résultats.

## 6. Dépannage « non connecté » après confirmation

Vérifier dans Supabase **Authentication → URL Configuration** que l'adresse suivante est autorisée exactement :

`https://guermoucheamin-cloud.github.io/doctorat-ia-expert/`

Puis vérifier :
- que le lien d'e-mail n'est pas expiré ou déjà utilisé ;
- que le fournisseur Email est activé ;
- que la page se charge en HTTPS ;
- que le navigateur autorise l'accès à Internet et au CDN jsDelivr.

Après confirmation, si le site affiche encore « Non connecté », saisir l'adresse et le mot de passe sur la page puis cliquer sur **Se connecter**. La confirmation d'adresse et l'ouverture d'une session sont deux étapes distinctes selon les paramètres du projet.

## Sécurité et limites

- Les mots de passe sont gérés par Supabase Auth ; ils ne sont pas stockés dans le navigateur par cette application.
- La clé publishable n'est pas un secret. La protection des données dépend des politiques RLS.
- La progression locale existante est conservée. La première synchronisation envoie son contenu au compte connecté.
- La synchronisation est manuelle ; il n'y a pas de fusion automatique entre appareils.
- Les mots de passe et les paramètres Auth sont administrés dans Supabase, pas dans GitHub Pages.


## 7. Activer le compte administrateur

1. Créer d'abord un compte normal dans l'application avec l'adresse e-mail qui sera celle de l'administrateur.
2. Confirmer cette adresse e-mail et vérifier que la connexion fonctionne.
3. Dans Supabase, ouvrir **SQL Editor → New query**.
4. Remplacer `ADMIN_EMAIL_A_REMPLACER` par l'adresse exacte du compte, puis exécuter :

```sql
insert into public.admin_users (user_id)
select id
from auth.users
where lower(email) = lower('ADMIN_EMAIL_A_REMPLACER')
on conflict (user_id) do nothing;
```

5. Recharger l'application ou se déconnecter puis se reconnecter avec ce compte. Le bouton **Espace administrateur** apparaîtra.

Si aucune ligne n'est insérée, vérifier que le compte existe bien dans **Authentication → Users** et que l'adresse e-mail est confirmée.

L'espace administrateur affiche les comptes ayant au moins une progression synchronisée : nom de profil, identifiant du compte, nombre d'examens, questions traitées, réussite et date de synchronisation. Il ne montre pas les mots de passe ni les adresses e-mail des candidats. La liste est limitée aux 500 dernières progressions synchronisées. Les candidats qui ne se sont jamais synchronisés ne figurent pas dans cette liste.

Pour retirer le rôle administrateur, exécuter dans le SQL Editor :

```sql
delete from public.admin_users
where user_id = (
  select id from auth.users
  where lower(email) = lower('ADMIN_EMAIL_A_REMPLACER')
);
```

**Important :** ne jamais ajouter de clé Supabase `service_role` ou `secret` dans le code du site. Le rôle administrateur est accordé uniquement depuis le SQL Editor, jamais par un formulaire public.
