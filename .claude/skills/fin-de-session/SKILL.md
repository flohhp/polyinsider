---
name: fin-de-session
description: Routine Git à suivre avant de terminer une session ou de rendre la main (commit de son travail, contrôle de zone, compte rendu).
---
# Fin de session

1. `uv run pytest` : s'il échoue, ne pas commiter de code cassé ; le dire dans le rapport.
2. `git branch --show-current` : tu dois être sur `mission/<ID>`. Sur `main` : arrête-toi et rends compte.
3. `git status` : repère tes fichiers (ceux de ta zone, `.claude/zones.toml`).
4. Ajoute **par chemins explicites** (`git add <fichier> ...`), jamais `git add -A` ni `git add .` : d'autres agents travaillent dans le même dossier.
5. Commit préfixé par l'ID : `M<ID>: <ce qui a été fait>`.
6. Un fichier modifié hors de ta zone : ne le commite pas, ne l'annule pas ; signale-le dans ton rapport.
7. Ajoute dans `.claude/agent-memory/<ton rôle>/` les leçons durables de la session (une ligne, avec la source), s'il y en a.
8. Rapport ou suivi à jour (skill `rapport-de-mission`). Ne pousse jamais : le coordinateur propose le push à l'utilisateur.
