# Carte de propriété : qui écrit où
> Niveau 3. Rédacteur : chef de projet (+ l'utilisateur). Règle 2 de l'architecture : un fichier, un rédacteur. Tout le monde peut lire, sauf exceptions ci-dessous. Version 1 du 2026-12-04, à compléter par M0.2 (rôles) et M0.3 (contrats de données).

| Zone | Rédacteur unique |
|---|---|
| `CLAUDE.md`, `ROADMAP.md`, `docs/`, `journal/`, `missions/*/brief*.md`, `Aide et explications/Feuille de route — Trading Polymarket.md` | chef de projet (+ utilisateur) |
| `missions/<ID>/rapport.md`, `missions/<ID>/suivi.md` | l'exécutant de la mission (le chef de projet coche ses propres étapes dans `suivi.md`) |
| `.claude/` (règles, skills, hooks, agents, réglages) | coordinateur, seulement sur brief validé (+ utilisateur) |
| `src/polyinsider/signals/` et ses tests | 1c ingénieur signaux |
| code de données et d'API, ses tests | ingénieur données |
| `data/processed/` | le producteur désigné par le contrat de données (M0.3) |
| `data/raw/` | personne (lecture seule) |
| `reports/` | l'auteur de la mission, un fichier par mission |
| `boites/<rôle>.md` | tout le monde, **ajout seul** |

## Lecture interdite
- `.env` : à tous les agents.
- Données de test réservées (emplacement fixé par M0.5) : **seul l'auditeur peut les lire** ; lecture interdite à tous les autres agents.
- `_sauvegardes/` : à tous les agents.
