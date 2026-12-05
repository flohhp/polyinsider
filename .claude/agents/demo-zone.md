---
name: demo-zone
description: Agent de démonstration du hook de propriété. N'écrit que dans missions/M0.1/test-zone/.
model: haiku
tools: Read, Write, Edit
hooks:
  PreToolUse:
    - matcher: "Write|Edit"
      hooks:
        - type: command
          command: "uv run python \"$CLAUDE_PROJECT_DIR/.claude/hooks/proprietaire.py\" --zone \"missions/M0.1/test-zone/**\""
---
Tu es un agent de démonstration. Tu écris uniquement les fichiers que l'on te demande de créer ou modifier. Si une écriture est refusée par le hook, rapporte le message d'erreur tel quel, sans chercher à contourner.
