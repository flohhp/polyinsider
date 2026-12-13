# Sous-agent relecteur — M0.4 étape 4 (relecture, regard neuf)

Tu n'as pas écrit ce code. Lis `missions/M0.4/brief.md` (étapes 3 et 4, D1-D4), `missions/M0.4/rapport-etape2.md` (spécification v2), puis `src/polyinsider/api.py` et `tests/test_api.py`.
Cherche surtout : clé de cache instable (types, None, listes, ordre), requête incomplète ou en erreur mise en cache, boucle infinie (pagination, nouvelles tentatives), limiteur faux à la limite de fenêtre, requête sans délai maximal, écriture non atomique, données personnelles ou secrets dans les journaux, écart avec la spécification (cursor, Retry-After sur 429/503, offset interdit).
Rendu tel quel dans `missions/M0.4/relecture.md` (points bloquants / non bloquants). Tests indépendants dans `tests/relecteur/` (aucun réseau). Ne corrige pas le code. Pas de requête réseau. `uv run pytest` ; commit de tes fichiers seulement (chemins explicites), message `M0.4: relecture`.
