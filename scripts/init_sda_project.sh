#!/usr/bin/env bash
# Bootstrap a new v2.0 SDA Architect Swarm project in 1 command!
set -euo pipefail

PROJECT_DIR="${1:-sda-project}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "Bootstrapping SDA Architect Swarm v2.0 workspace in: $PROJECT_DIR"
mkdir -p "$PROJECT_DIR"/{docs/uml,prototype,sprints,src/{presentation,application,domain,infrastructure},tests,.agents/skills/sda-architect-swarm}

cp -r "$SKILL_ROOT"/* "$PROJECT_DIR/.agents/skills/sda-architect-swarm/"
cp "$SKILL_ROOT/templates/brain.md" "$PROJECT_DIR/brain.md"
cp "$SKILL_ROOT/templates/SPRINT_BOARD_TEMPLATE.md" "$PROJECT_DIR/sprints/SPRINT_BOARD.md"

echo "Done! Project ready at: $PROJECT_DIR"
echo "1. (Optional) Generate your optimal model routing table:"
echo "   python3 \"$PROJECT_DIR/.agents/skills/sda-architect-swarm/scripts/model_router.py\" --available \"qwen3,deepseek-v3,gemini-flash,claude-opus\""
echo "2. Open '$PROJECT_DIR' in your AI coding tool and say:"
echo "   \"Activate sda-architect-swarm. Run model discovery, start the Client-Call Discovery Squad, and help me build my project.\""
