# Rapport de mutation des nouveaux tests (tests/test_mitts_ofir.py)

Chaque mutation est appliquee seule sur une copie du code ; la copie importee a ete verifiee. Etat de base : 25 passed, 1 xfailed.

| Mutation | Nouveaux tests qui echouent |
|---|---|
| 1a inversion paiement_token1 / paiement_token2 | `test_resolution_token2_gagne` (+ 4 anciens) |
| 1b retrait de `WHERE closed = 1` | `test_marche_non_resolu[closed=0]` |
| 1c retrait de `IN (0,1)` (somme = 1 gardee) | `test_marche_non_resolu[0.5]` et `[0.0005]` |
| 2a `>` -> `>=` filtre z | `test_filtre_z_est_strict` |
| 2b filtre sur `greatest(z,0)` | aucun : mutation equivalente |
| 2c pas d'ecretage en modele "article" | `test_filtre_z_garde_seulement_z_superieur_a_2[article]` |
| 2d ecretage aussi en "notre_choix" | `test_filtre_z_garde_seulement_z_superieur_a_2[notre_choix]`, `test_ecart_type_nul_score_defini` (XPASS strict) |
| 2e `nullif(sd_bet,0)` remplace par `coalesce(nullif(...),1)` | `test_ecart_type_nul`, `test_ecart_type_nul_score_defini` |
| 3a volume `>=` -> `>` | `test_seuil_volume_marche` |
| 3b acheteurs `>=` -> `>` | `test_seuil_nombre_acheteurs`, `test_seuil_volume_marche`, `test_seuil_achat_wallet`, `test_seuil_fenetre_tardive`, `test_resolution_token2_gagne`, `test_marche_non_resolu` (x3), `test_ecart_type_nul` |
| 3c achat 500 $ `>=` -> `>` | `test_seuil_achat_wallet`, `test_ecart_type_nul` |
| 3d fenetre tardive `>=` -> `>` | `test_seuil_fenetre_tardive` |
| 3e acheteurs comptes apres le filtre 500 $ | `test_seuil_achat_wallet`, `test_seuil_nombre_acheteurs` |
| 3f vendeurs comptes comme acheteurs | `test_seuil_nombre_acheteurs` |
| 3g DEBUT `>=` -> `>` | `test_bornes_periode_etude` |
| 3h FIN `<` -> `<=` | `test_bornes_periode_etude` |
| 4 correctif `coalesce(z_bet_cross, 0)` dans le score | `test_ecart_type_nul_score_defini` (XPASS strict, comme prevu) |

## Survivante
- 2b : equivalente. `greatest(z,0) > 2` equivaut a `z > 2` tant que le seuil est >= 0, et un z NULL donne 0. Aucun test a ajouter.

## Tests inutiles
Aucun : chaque nouveau test tue au moins une mutation.

## Remarque
La detection de 3b repose surtout sur le fait que presque tous les jeux de test ont exactement 3 acheteurs ; couverture fragile si les jeux changent.
