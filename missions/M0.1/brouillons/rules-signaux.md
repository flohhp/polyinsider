---
paths:
  - "src/polyinsider/signals/**"
  - "tests/**"
  - "reports/**"
---
# Règles — signaux, tests et rapports

- **Reproduire avant d'innover** : ne pas inventer de nouveaux signaux tant que P1 n'est pas validée.
- Toute affirmation sur un seuil ou une méthode issue d'un papier doit citer le fichier PDF et la page (`papiers scientifiques/<fichier>.pdf p.X`). Si le seuil n'est pas trouvé, écrire `SEUIL INCONNU` — ne jamais le deviner.
- Modèle par défaut : `"notre_choix"` (paire = portefeuille × marché). Le modèle `"article"` sert uniquement à vérifier la reproduction de l'article.
- Avant de modifier `src/polyinsider/signals/mitts_ofir.py`, lis `docs/signaux-mitts-ofir.md`.
- Pièges à connaître pour les signaux : Q1, Q2, Q5, Q11 à Q17 dans `docs/pieges.md` (Q13 : jamais de signal qui utilise le résultat du marché dans un score « temps réel »).
