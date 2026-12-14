#!/usr/bin/env bash
# Universal Installer for Software Design STs (/todo)
# Attaches /todo to Antigravity, Claude Code, Gemini CLI, Cursor, Windsurf, Codex, Copilot & any AI agent!
#
# Usage:
#   bash install.sh              -> installs globally + into current project directory
#   bash install.sh --global     -> installs globally only (Antigravity plugin + Claude/Gemini global /todo)
#   bash install.sh --project    -> installs into current project directory only
set -euo pipefail

REPO_URL="https://github.com/Ahmad-Ali-Shah/TODO-SE.git"
MODE="${1:-both}"

# Resolve source directory (supports both local clone and `curl ... | bash`)
TMP_CLONE=""
if [ -f "$(dirname "${BASH_SOURCE[0]:-}")/plugin.json" ] 2>/dev/null; then
  SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
else
  TMP_CLONE="$(mktemp -d)"
  trap 'rm -rf "$TMP_CLONE"' EXIT
  echo "Downloading Software Design STs (TODO-SE)..."
  git clone --depth 1 -q "$REPO_URL" "$TMP_CLONE"
  SRC_DIR="$TMP_CLONE"
fi

install_global() {
  echo "Installing Software Design STs (/todo) globally..."

  # 1. Antigravity Plugin + Global Skill
  AGY_PLUGIN="$HOME/.gemini/config/plugins/software-design-sts"
  mkdir -p "$AGY_PLUGIN" "$HOME/.gemini/config/skills/todo"
  cp -r "$SRC_DIR"/{plugin.json,assets,agents,references,templates,scripts,skills,commands,LICENSE} "$AGY_PLUGIN/"
  cp "$SRC_DIR/skills/todo/SKILL.md" "$HOME/.gemini/config/skills/todo/SKILL.md"

  # 2. Claude Code global /todo command
  mkdir -p "$HOME/.claude/commands"
  cp "$SRC_DIR/commands/todo.md" "$HOME/.claude/commands/todo.md"

  # 3. Gemini CLI global /todo command
  mkdir -p "$HOME/.gemini/commands"
  cp "$SRC_DIR/commands/todo.toml" "$HOME/.gemini/commands/todo.toml"

  echo "  [OK] Antigravity Plugin  -> $AGY_PLUGIN"
  echo "  [OK] Claude Code /todo   -> $HOME/.claude/commands/todo.md"
  echo "  [OK] Gemini CLI /todo    -> $HOME/.gemini/commands/todo.toml"
}

install_project() {
  TARGET="$(pwd)"
  echo "Attaching Software Design STs (/todo) to project: $TARGET"

  # 1. Universal .agents/skills/todo (Antigravity, Codex, OpenCode, generic agents)
  mkdir -p "$TARGET/.agents/skills/todo"
  cp -r "$SRC_DIR"/{agents,references,templates,scripts,assets} "$TARGET/.agents/skills/todo/"
  cp "$SRC_DIR/skills/todo/SKILL.md" "$TARGET/.agents/skills/todo/SKILL.md"

  # 2. Claude Code project /todo command
  mkdir -p "$TARGET/.claude/commands"
  cp "$SRC_DIR/commands/todo.md" "$TARGET/.claude/commands/todo.md"

  # 3. Gemini CLI project /todo command
  mkdir -p "$TARGET/.gemini/commands"
  cp "$SRC_DIR/commands/todo.toml" "$TARGET/.gemini/commands/todo.toml"

  # 4. Cursor & Windsurf rule
  mkdir -p "$TARGET/.cursor/rules"
  cp "$SRC_DIR/commands/todo.mdc" "$TARGET/.cursor/rules/todo.mdc"

  # 5. Initialize living brain.md if not already present
  if [ ! -f "$TARGET/brain.md" ]; then
    cp "$SRC_DIR/templates/brain.md" "$TARGET/brain.md"
    echo "  [OK] Created living brain.md"
  fi

  # 6. Append /todo hook to AGENTS.md (if not already registered)
  if [ ! -f "$TARGET/AGENTS.md" ] || ! grep -q "Software Design STs" "$TARGET/AGENTS.md" 2>/dev/null; then
    cat >> "$TARGET/AGENTS.md" <<'EOF'

## Software Design STs (`/todo`)
When the user types `/todo <idea>`, immediately read `.agents/skills/todo/SKILL.md`, start the 3-agent jargon-free Client-Call Discovery Squad (`agents/CLIENT_DISCOVERY_SQUAD.md`), run model routing (`scripts/model_router.py`), keep `brain.md` updated automatically, and never write production code before the UML design and animated HTML/CSS/SVG prototype are approved.
EOF
  fi

  echo "  [OK] Universal Skill     -> $TARGET/.agents/skills/todo/"
  echo "  [OK] Claude Code /todo   -> $TARGET/.claude/commands/todo.md"
  echo "  [OK] Gemini CLI /todo    -> $TARGET/.gemini/commands/todo.toml"
  echo "  [OK] Cursor / Windsurf   -> $TARGET/.cursor/rules/todo.mdc"
  echo "  [OK] AGENTS.md hook      -> $TARGET/AGENTS.md"
}

case "$MODE" in
  --global)  install_global ;;
  --project) install_project ;;
  both|*)    install_global; install_project ;;
esac

echo ""
echo "Done! Open your AI coding tool and type:"
echo "  /todo <describe what you want to build>"
