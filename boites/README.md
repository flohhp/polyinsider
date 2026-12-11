# Boîtes aux lettres entre rôles
> Niveau 3.

- Un fichier par destinataire : `boites/<rôle>.md`. Noms possibles : `chef-de-projet`, `coordinateur`, `utilisateur`, ou le `name` d'une fiche de `.claude/agents/`. Créer le fichier s'il n'existe pas.
- **Ajout seul** : on ajoute une ligne à la fin ; on ne modifie ni ne supprime jamais une ligne existante.
- Format d'un message : `AAAA-MM-JJ — de <rôle> — message — [OUVERT]`.
- Pour clore un message, le destinataire ajoute une nouvelle ligne : `AAAA-MM-JJ — de <rôle> — [RÉSOLU] message du AAAA-MM-JJ — réponse`.
- Le hook de fin de session écrit seul dans `boites/coordinateur.md`. Avant d'agir sur une de ses lignes, le coordinateur vérifie avec `git status` (elle peut concerner un autre agent ou être déjà traitée), puis la clôt.
