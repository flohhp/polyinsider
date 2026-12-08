---
name: maj-feuilles-de-route
description: Mettre à jour ROADMAP.md, journal/ et la feuille de route humaine après un changement de statut ou une décision. Réservé au chef de projet et, plus tard, à l'archiviste.
---
# Mettre à jour les feuilles de route

Utilisateurs : le chef de projet (chat claude.ai) et, plus tard, l'archiviste. Les autres agents rendent compte avec la skill `rapport-de-mission`.

1. Relire `ROADMAP.md`, `journal/<mois>.md` et `Aide et explications/Feuille de route — Trading Polymarket.md` juste avant d'écrire, en vérifiant aussi leur taille.
2. Mettre à jour le statut de la tâche ou de la mission dans `ROADMAP.md`, selon les conventions écrites en tête de ce fichier.
3. Ajouter une entrée datée **en haut** de `journal/<mois>.md` : `AAAA-MM-JJ — [ID] — fait / résultat`, avec résultats chiffrés et chemins des fichiers produits. Ne jamais supprimer l'historique d'une tâche `[ECHEC]` : écrire pourquoi elle a échoué.
4. Même changement dans la feuille de route humaine, en français simple, sans jargon de code. Les deux doivent raconter la même chose. Légende : ✅ fait (Fait ✔, [FAIT]) · ✅ (à valider) (Fait, à valider) · 🔄 en cours · ⏳ à faire · 💡 proposée · ⏸️ reporté · 🗑️ abandonné · ❌ échec · ⛔ bloqué.
5. Décision validée par l'utilisateur → l'ajouter à `docs/decisions.md`, et faire **renvoyer** la tâche concernée de `ROADMAP.md` vers cette décision (sans la recopier).
6. Information qui ne vaut plus → la retirer des niveaux 1 à 3 et la consigner dans `journal/`.
7. Mission validée → demander au coordinateur de déplacer son dossier dans `journal/missions/<ID>/`.
8. Prévenir l'utilisateur que c'est fait.
