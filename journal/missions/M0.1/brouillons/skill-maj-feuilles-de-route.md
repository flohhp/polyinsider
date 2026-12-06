---
name: maj-feuilles-de-route
description: Mettre à jour ROADMAP.md, journal/ et la feuille de route humaine après un changement de statut ou une décision. Réservé au chef de projet et, plus tard, à l'archiviste.
---
# Mettre à jour les feuilles de route

Utilisateurs : le chef de projet (chat claude.ai) et, plus tard, l'archiviste. Les autres agents ne l'utilisent pas : ils rendent compte dans `missions/<ID>/rapport.md`.

1. Relire `ROADMAP.md`, `journal/<mois>.md` et `Aide et explications/Feuille de route — Trading Polymarket.md` juste avant d'écrire (taille du fichier comprise) : ne jamais écraser depuis une version en mémoire.
2. Mettre à jour le statut de la tâche ou de la mission dans `ROADMAP.md`. Convention : `[FAIT]` `[EN COURS]` `[A FAIRE]` `[ECHEC]` `[BLOQUE]` `[ABANDONNE]` ; identifiants stables, jamais renumérotés.
3. Ajouter une entrée datée **en haut** de `journal/<mois>.md` : `AAAA-MM-JJ — [ID] — fait / résultat`, avec résultats chiffrés et chemins des fichiers produits. Ne jamais supprimer l'historique d'une tâche `[ECHEC]` : écrire pourquoi elle a échoué.
4. Même changement dans la feuille de route humaine (légende ✅ fait · 🔄 en cours · ⏳ à faire · ❌ échec · ⛔ bloqué), en français simple, sans jargon de code. Les deux doivent raconter la même chose.
5. Décision validée par l'utilisateur → l'ajouter aussi à `docs/decisions.md`.
6. Prévenir l'utilisateur que c'est fait.
