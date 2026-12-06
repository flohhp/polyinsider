# Carte de propriété : qui écrit où
> Niveau 3. Règle : un fichier, un rédacteur. Deux exceptions seulement : `suivi.md` (deux rédacteurs, chacun coche ses propres étapes) et `boites/` (tout le monde, ajout seul). Tout le monde peut lire, sauf la section « Lecture interdite ». À compléter par M0.2 (noms des rôles) et M0.3 (contrats de données).

| Zone | Rédacteur |
|---|---|
| `CLAUDE.md`, `ROADMAP.md`, `docs/`, `journal/` | chef de projet (+ utilisateur) |
| `Aide et explications/Feuille de route — Trading Polymarket.md` (feuille de route humaine) | chef de projet (+ utilisateur) |
| reste de `Aide et explications/` (PDF et notes) | utilisateur seul |
| `missions/<ID>/brief*.md` | chef de projet |
| `missions/<ID>/sous-agents/` (briefs des sous-agents d'une mission) | l'agent qui lance ces sous-agents |
| `missions/<ID>/suivi.md` | l'exécutant de la mission ; le chef de projet coche ses propres étapes |
| autres fichiers de `missions/<ID>/` (rapports, audits, résultats) | l'exécutant de la mission |
| `.claude/` (règles, skills, hooks, agents, réglages) | coordinateur, seulement sur brief validé (+ utilisateur) |
| `scripts/` | coordinateur, seulement sur brief validé |
| `src/polyinsider/signals/` et ses tests | ingénieur signaux |
| code de données et d'API, ses tests | ingénieur données |
| `data/processed/` | le producteur désigné par le contrat de données (M0.3) |
| `data/raw/` | personne (lecture seule) |
| `reports/` | l'auteur de la mission, un fichier par mission |
| `boites/` | tout le monde, ajout seul |

## Lecture interdite
- `.env` : à tous les agents.
- `_sauvegardes/` : à tous les agents.
- Données de test réservées (emplacement fixé par M0.5) : **seul l'auditeur de backtest peut les lire** ; lecture interdite à tous les autres agents.
