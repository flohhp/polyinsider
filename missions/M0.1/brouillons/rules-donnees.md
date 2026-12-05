---
paths:
  - "src/polyinsider/*.py"
  - "src/polyinsider/data/**"
  - "notebooks/**"
  - "data/**"
---
# Règles — données et API

- Les données brutes téléchargées vont dans `data/raw/` (ignoré par Git), les données nettoyées dans `data/processed/` au format Parquet. Ne jamais modifier `data/raw/`.
- Accès réseau à Polymarket : depuis la France, `*.polymarket.com` est bloqué (antivirus Bitdefender / blocage ANJ). L'utilisateur doit activer un VPN US. Si une requête échoue (timeout, erreur TLS, page de blocage), **demander à l'utilisateur de vérifier son VPN** avant de déboguer le code.
- Mettre en cache sur disque chaque réponse d'API (idempotence, limites de débit : Data API ≈ 1 000 req/10 s, `/v2/trades` ≈ 200 req/10 s ; gérer `429` + `Retry-After`).
- Routes Data API v2, pagination par curseur, documentation : `docs/ressources.md`.
- Pièges à connaître pour les données : Q1 à Q10 dans `docs/pieges.md` (surtout Q2 sens des trades mal classé, Q7 unités, Q8 trous).
