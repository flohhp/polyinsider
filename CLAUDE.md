# CLAUDE.md

Projet : détection d'informed trading sur Polymarket et stratégie de copy-trading (Python 3.12, uv, Windows).

**Avant toute tâche, lis `ROADMAP.md` en entier** : objectifs, avancement, tâche en cours, règles et pièges connus.
Mets `ROADMAP.md` ET `Aide et explications/Feuille de route — Trading Polymarket.md` à jour dès qu'une tâche change de statut (voir section 0 de ROADMAP.md). Lis aussi la section 7 (messages qui te sont adressés).

@ROADMAP.md

## Commandes
- Lancer : `uv run python <script>.py` ; tests : `uv run pytest`
- Ajouter une dépendance : `uv add <paquet>` (jamais pip)

## Rappels courts
- L'utilisateur apprend et ne connaît que Python : explique brièvement les choix non évidents.
- Accès Polymarket depuis la France = VPN US obligatoire. Si une requête échoue, demande d'abord si le VPN est actif.
- Jamais de clé privée dans le code ni dans Git.
