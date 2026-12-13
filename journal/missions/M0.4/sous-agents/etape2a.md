# Sous-agent ingenieur-donnees — M0.4 étape 2a (inspection du SDK, SANS RÉSEAU)

Contexte : `missions/M0.4/brief.md` (lis-le, ainsi que CLAUDE.md, docs/ressources.md sections Stack et Data API v2).
Tâche : lire le code du SDK `polymarket-client` installé dans `.venv` (ne rien installer, aucune requête réseau, aucun script qui appelle l'API).
Écrire `missions/M0.4/rapport-etape2.md` avec une section « 2a. SDK » :
- routes de la Data API v2 couvertes (au moins /v2/status, /v2/biggest-winners, /v2/trades) ;
- type renvoyé (JSON brut, dict, objets typés ?) et moyen d'obtenir le JSON brut ;
- gestion des pages, des nouvelles tentatives et de l'erreur 429 ;
- délai maximal par requête ;
- possibilité de remplacer le transport HTTP pour les tests sans réseau.
Conclure par une recommandation SDK ou `httpx` en 2-3 phrases.
Ne modifie aucun autre fichier. Pas de commit (le coordinateur commite).
