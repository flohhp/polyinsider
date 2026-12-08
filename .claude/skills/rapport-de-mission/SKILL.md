---
name: rapport-de-mission
description: Écrire le compte rendu d'une mission ou d'une étape dans missions/<ID>/, pour que le chef de projet mette à jour la mémoire commune.
---
# Rapport de mission

Fichier : `missions/<ID>/rapport.md`, ou `missions/<ID>/rapport-<partie>.md` pour une étape ou une partie. Écrit par l'exécutant, puis commit sur la branche de mission : `<ID>: rapport`.

Sections, dans cet ordre, courtes :
1. **Exécutant, date, statut** (terminée / arrêtée / bloquée).
2. **Ce qui a été fait** : commandes clés, commits (hash + message).
3. **Résultats chiffrés** et chemins des fichiers produits.
4. **Tests** : commande et résultat exact.
5. **Écarts au brief et imprévus**, avec ce que tu as fait.
6. **Faits nouveaux** à intégrer à la mémoire commune, chacun avec sa source (fichier, commande, PDF + page) et son statut (hypothèse / vérifié par X).
7. **Fichiers lus** pendant la mission.
8. **Questions ouvertes** pour l'utilisateur ou le chef de projet.
