---
paths:
  - "src/polyinsider/*.py"
  - "src/polyinsider/data/**"
  - "notebooks/**"
  - "data/**"
---
# Règles — données et API

- Mettre en cache sur disque chaque réponse d'API (une même requête ne doit pas être refaite).
- Routes, pagination, limites de débit et gestion de l'erreur 429 : `docs/ressources.md`.
- Pièges à connaître pour les données : Q1 à Q10 dans `docs/pieges.md` (surtout Q2 sens des trades mal classé, Q7 unités, Q8 trous).
- Fichiers de `data/processed/` : appeler `trouver` de `polyinsider.contrats` avant tout calcul, puis `ecrire` ; lire par `lire`, qui vérifie le format. Formats : `docs/contrats.toml`.
- Data API : passer par `polyinsider.api` (`ClientAPI`), jamais par `httpx` ni par le SDK directement. Réglages et limites : `docs/ressources.md` (« Data API v2 ») ; pièges Q28 à Q31 de `docs/pieges.md`.
