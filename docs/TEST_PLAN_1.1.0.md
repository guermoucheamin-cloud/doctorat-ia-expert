# Plan de vérification — version web 1.1.0

## Contrôles statiques effectués

- Syntaxe JavaScript de la page : compilation réussie avec le parseur JavaScript.
- Présence du nouveau mode adaptatif et de ses libellés FR/EN/AR.
- Suivi des tentatives et réussites par thème.
- Persistance locale et transport des statistiques par thème dans le payload Supabase.
- Compatibilité des anciens profils : absence de topicStats initialisée comme objet vide.
- Références de cache des quatre banques actualisées en v=110.
- README et CHANGELOG alignés sur la version 1.1.0.

## Vérifications fonctionnelles à effectuer dans le navigateur

1. Ouvrir la page GitHub Pages sur mobile et ordinateur ; vérifier l'affichage et le chargement des quatre banques.
2. Basculer FR → EN → AR ; vérifier le sens RTL en arabe et les libellés du nouveau mode.
3. Réaliser un entraînement normal : une correction doit apparaître après chaque réponse.
4. Réaliser un concours blanc : aucune correction ne doit apparaître avant le bilan ; le bilan doit distinguer les réponses réussies et à revoir.
5. Réaliser quelques réponses sur plusieurs thèmes, revenir à l'accueil et vérifier les taux de maîtrise.
6. Lancer le mode adaptatif et vérifier que les thèmes moins maîtrisés sont davantage représentés, sans exclure les thèmes peu évalués.
7. Recharger la page : l'historique et les statistiques locales doivent rester présents.
8. Si Supabase est configuré, synchroniser puis restaurer sur un autre appareil ; vérifier que topicStats est conservé.
9. Tester un ancien compte dont le payload ne contient pas topicStats : l'application doit l'ouvrir sans erreur.

## Limites

- Les vérifications statiques ne remplacent pas les essais navigateur réels.
- La disponibilité effective de GitHub Pages dépend de la fin du déploiement après fusion.
- Aucun changement du schéma SQL Supabase n'est requis pour cette version : topicStats est inclus dans le JSON payload existant.
- Le classement adaptatif est une heuristique pédagogique explicable, pas une mesure psychométrique.
