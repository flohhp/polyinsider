# Brief sous-agent — M0.3 étape 3 : relecture de `polyinsider.contrats`

- Rédigé par : coordinateur, 2026-12-11. Exécutant : `relecteur` (Sonnet, neuf : tu n'as pas écrit ce code). Branche `mission/M0.3`. Mission critique.

## Objectif
Relire `src/polyinsider/contrats.py` et `tests/test_donnees_contrats.py` et chercher des défauts, surtout :
1. un identifiant qui changerait pour une même entrée (ordre des clés, types, flottants, chemins Windows `\`, accents, majuscules) ou qui resterait identique pour des entrées différentes ;
2. un cache d'empreinte qui accepterait un fichier modifié (taille ou date identiques, mtime en ns, chemin relatif vs absolu) ;
3. une écriture non atomique ou qui laisse un demi-fichier (`.tmp`, Parquet sans manifeste) ;
4. un `verifier(complet=True)` qui passerait à côté d'un vide, d'un doublon (y compris clé composite avec NULL), d'une valeur hors bornes ou hors `valeurs` ;
5. `trouver` qui réutiliserait un fichier qu'il ne devrait pas. Règles voulues : identifiant calculé avec le **dernier commit qui a touché `src/` ou `docs/contrats.toml`** (pas HEAD) ; code non propre aujourd'hui → `None` ; manifeste avec `code_propre = false` → jamais repris, même si le code est redevenu propre ; manifeste absent ou illisible → `None` ;
6. tout écart avec `missions/M0.3/brief.md` (étape 2, fonctions 1 à 9) et `docs/contrats.toml` (règles communes) ; tests qui ne testent rien (assertions trop faibles, test qui passerait même si le code était faux).

## Lectures
`missions/M0.3/brief.md` (étape 2), `docs/contrats.toml`, `missions/M0.3/sous-agents/brief-ingenieur-donnees.md`, `missions/M0.3/rapport-contrats-module.md` (points douteux listés par l'auteur : donne ton avis sur chacun), puis le code et les tests.

## Rendu
- `missions/M0.3/relecture.md` : liste numérotée, chaque point classé **bloquant** / **à corriger** / **remarque**, avec fichier:ligne, scénario concret (entrée → résultat faux) et correction proposée. Termine par un avis global : bloquant restant, oui ou non.
- Tests indépendants dans `tests/relecteur/test_contrats_*.py` : écris-les à partir du brief et de `docs/contrats.toml`, pas en recopiant les tests de l'auteur ; chaque défaut trouvé doit avoir un test qui échoue (marque-le `xfail(strict=True)` avec la raison, pour que la suite reste verte). Ne modifie ni le code relu ni ses tests.
- Si tu constates un défaut dans `docs/contrats.toml`, signale-le dans `relecture.md` (tu ne le modifies pas).

## Cadre
`uv run ...` seulement, jamais `--active`. Pas de réseau, rien dans `data/raw/`, aucun calcul de plus de 5 minutes. Fin : skill `fin-de-session` (commits par chemins explicites, préfixe `M0.3:`), pas de push.
