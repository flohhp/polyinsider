# Brouillon du chef de projet — mise à jour de la mémoire après M0.4

Rédigé par le chef de projet le 2026-12-13. À installer par le coordinateur sur `main`, sans reformuler. Relire chaque fichier avant de le modifier.

## 1. `.claude/rules/donnees.md`
Ajouter à la fin :
```
- Data API : passer par `polyinsider.api` (`ClientAPI`), jamais par `httpx` ni par le SDK directement. Réglages et limites : `docs/ressources.md` (« Data API v2 ») ; pièges Q28 à Q31 de `docs/pieges.md`.
```

## 2. Au moment de l'archivage de M0.4 (après validation par l'utilisateur)
Après `git mv missions/M0.4 journal/missions/M0.4`, remplacer `missions/M0.4/` par `journal/missions/M0.4/` dans `ROADMAP.md` (P0.8, P1.2) et `docs/decisions.md` (2026-12-13), puis `uv run python scripts/verif_memoire.py` (0 problème).
