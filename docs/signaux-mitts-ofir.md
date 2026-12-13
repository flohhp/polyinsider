# Fiche technique — signaux de Mitts & Ofir (tâche P1.4, mission M1.2)
> Niveau 3. À lire avant de modifier `src/polyinsider/signals/mitts_ofir.py`. Statut de la tâche : `ROADMAP.md`. Source : `papiers scientifiques/From Iran to Taylor Swift Informed Trading in Prediction Markets.pdf`, p.60-67 (numérotation imprimée).

## Code et commandes
- Code : `src/polyinsider/signals/mitts_ofir.py` (une fonction par étape + score composite) ; tests : `tests/test_mitts_ofir.py`.
- Lancer : `uv run python -m polyinsider.signals.mitts_ofir`. Option `--modele article`, ou encadré « CHOIX DU MODÈLE » en haut du code.
- Pipeline DuckDB (étapes de l'article) : aggregate fill filter (voir Q1) → volume du marché ≥ 10 000 $ → au moins 3 acheteurs → achat ≥ 500 $ → z_bet_cross > 2 ou z_bet_within > 2 → score. Écarts du code par rapport à ces règles : bugs B3 et B4 ci-dessous.

## Deux modèles
- **`notre_choix` (modèle par défaut, à utiliser pour tout le projet)** : paire = (wallet, marché), achats OUI et NON additionnés, z négatifs conservés.
- **`article`** : paire = (wallet, marché, token d'issue), z négatifs ramenés à 0 dans le score. Il sert uniquement à vérifier que le code reproduit l'article.
- Pourquoi `notre_choix` : dans le modèle de l'article, un wallet qui achète OUI et NON apparaît comme deux paris directionnels, et l'écrêtage des z négatifs fait remonter de gros perdants.
- Les deux modèles seront comparés sur les cas connus en P1.6.

## Résultats
- Sorties : `data/processed/mo_paires_suspectes_<modele>.parquet`.
- 2026-11-30, calcul complet en `notre_choix` (février 2024 → février 2026, 39 min) → `data/processed/mo_paires_suspectes_notre_choix.parquet`.
- 2026-11-30, calcul complet en `article` (43 min) → `data/processed/mo_paires_suspectes_article.parquet`. Unité confirmée au dollar près sur le top 6 de la Table 2 (p.67). Tout est reproduit sauf `z_profit_cross` (détails : `journal/2026-11.md`).

## Écarts avec l'article
- E1. `z_profit_cross` est 8 à 75 fois plus grand chez nous. Piste : écart-type calculé sur les seules paires signalées. **Reporté** (décision du 2026-12-04 : `docs/decisions.md`).
- E2. Profit du n°8 de la Table 2 (`0x6c4854affe…`) : article +588 671 $, nous −16 119 $. Piste : bug B1 ci-dessous.

## Points incertains de la méthode
- Échelle des termes late / dir dans la formule de la note 355.
- Définition exacte de directional_score.
- Population de référence des z-scores.
- z_bet_within : moyenne incluant ou non le marché courant.
- z négatifs ramenés à 0 ou non (le score minimum publié, 40,0 = 20 × 2, le suggère).

## Bugs connus (relevés le 2026-12-02 par les relecteurs, non corrigés)
- B1. Un marché n'est « résolu » que s'il est fermé avec des prix finaux exactement 0 / 1 (`mitts_ofir.py:196-198`) ; sinon profit vide et z_profit = 0. Ampleur (rapport M0.3) : 102 836 marchés fermés sur 684 077, dont 32 071 à 0,5 / 0,5 et plus de 35 000 à 0,0005 / 0,9995 ou l'inverse, sans doute réellement tranchés.
- B2. **« Bug σ nul »** : les z vides (écart-type nul, σ = 0) sont éliminés sans avertissement (`:318-322`) ; de plus, le filtre z > 2 est appliqué avant l'écrêtage (`:357`). À corriger dans M1.2.
- B3. Le volume de 10 000 $ est le volume d'achat par issue (`:257-261`) ; la fenêtre « tardive » est de 48 h avant le dernier trade du marché, pas avant l'annonce (`:219-228`), voir Q12.
- B4. Le nombre d'acheteurs est compté avant le filtre des 500 $.
- B5. `mo_fills_agreges.parquet` n'est jamais recalculé si la période ou la source change (`:148`). Correction en M1.2 : passer par `trouver` de `polyinsider.contrats` et produire les contrats `fills` et `paires_suspectes` ; ce fichier n'a ni `transaction_hash` ni `log_index`, il sera régénéré.
- B6. Le résumé final (`:366-393`) lit `answer1` / `answer2`, absentes des données de test.
- Tests manquants, par priorité : résolution (NON gagnant, 0,5 / 0,5, marché non fermé) ; filtre z (σ nul, ordre filtre → écrêtage avec le vrai seuil) ; seuils à leur valeur exacte. Les tests du score refont la formule du code : une mauvaise lecture de la note 355 passerait inaperçue.
