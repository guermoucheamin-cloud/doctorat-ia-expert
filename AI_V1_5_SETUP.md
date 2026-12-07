# Préparation Doctorale — version 1.5.0 (architecture hybride)

Cette livraison est préparée sur la branche `feature/v1.5.0-hybrid-ai`. Elle n'écrase pas la version publiée 1.4.0 sur `main`.

## Fonctionnement

- **Mode local, toujours disponible :** conseils pédagogiques déterministes à partir de la question et des statistiques de maîtrise déjà présentes dans le navigateur.
- **Mode IA externe, facultatif :** l'application appelle la fonction Supabase `ai-tutor` uniquement lorsqu'un candidat est connecté. La clé du fournisseur IA reste côté serveur, jamais dans `index.html`.
- **Repli automatique :** si le service externe est désactivé, indisponible ou renvoie une erreur, l'application affiche la réponse locale.
- Les questions envoyées au tuteur ne sont pas ajoutées à l'historique du candidat. Seule la question, le parcours et un résumé des thèmes faibles sont transmis au service externe.
- Limite de coût : 15 requêtes par compte et par jour, contrôlées côté serveur. Modèle par défaut : `gpt-4o-mini`, configurable avec `OPENAI_MODEL`.

## Préservation des données

La mise à jour de l'interface conserve la clé de stockage navigateur existante `doctorat-ia-expert-v060`, les structures `history`, `mistakes`, `seen`, `topicStats` et `studyPlan), ainsi que les appels de synchronisation/restauration existants.

La migration SQL est strictement additive : elle crée uniquement `ai_tutor_usage` et `consume_ai_tutor_quota`. Elle ne modifie ni ne supprime `candidate_progress`, `admin_users`, `suggestion_box`, les comptes Auth, ni les données déjà enregistrées.

## Activation Supabase (à faire une seule fois)

1. Dans Supabase → SQL Editor, exécuter `supabase/migrations/20261207_ai_tutor.sql`.
2. Dans Supabase → Edge Functions, déployer `supabase/functions/ai-tutor/index.ts` comme fonction `ai-tutor` (JWT verification activée).
3. Ajouter le secret serveur `OPENAI_API_KEY`. Facultativement, définir `OPENAI_MODEL` (par défaut `gpt-4o-mini`).
4. Ne jamais mettre la clé OpenAI ni la clé `service_role` dans le code du navigateur, le dépôt ou GitHub Pages.
5. Tester avec un compte candidat connecté : une demande doit renvoyer une réponse externe. Sans secret ou sans déploiement, le mode local reste opérationnel.

Déploiement possible avec Supabase CLI :
```bash
supabase secrets set OPENAI_API_KEY=...
supabase secrets set OPENAI_MODEL=gpt-4o-mini
supabase functions deploy ai-tutor
```

## Sécurité et limites

- La fonction exige une session Supabase valide et vérifie l'identité côté serveur.
- Les origines non autorisées sont refusées.
- Le quota journalier est appliqué côté serveur via une fonction SQL atomique.
- Les entrées sont limitées à 1 500 caractères ; la sortie est limitée à 650 tokens.
- Aucune clé secrète n'est exposée au navigateur.
- Les limites d'usage et le coût réel dépendent aussi du tarif du fournisseur et du modèle configuré.
- Les réponses IA peuvent contenir des erreurs : elles restent des aides pédagogiques et doivent être vérifiées, notamment pour les preuves, les formules et les références.

## Contrôles avant publication

- Vérifier connexion/inscription/récupération du mot de passe.
- Vérifier les profils locaux et les profils synchronisés.
- Vérifier un quiz, un concours blanc, les corrections et l'historique.
- Vérifier le tableau de bord, le rôle administrateur et la boîte à idées.
- Vérifier synchronisation puis restauration sur un compte de test.
- Tester le tuteur en mode local, puis avec la fonction externe activée.
- Ne fusionner vers `main` qu'après ces tests et après validation de la configuration Supabase.
