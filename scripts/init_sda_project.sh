#!/usr/bin/env bash
# Bootstrap a new Software Design STs (/todo) project in 1 command!
set -euo pipefail

PROJECT_DIR="${1:-todo-se-project}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "Bootstrapping Software Design STs (/todo) workspace in: $PROJECT_DIR"
mkdir -p "$PROJECT_DIR"/{docs/uml,prototype,sprints,src/{presentation,application,domain,infrastructure},tests}

(cd "$PROJECT_DIR" && bash "$REPO_ROOT/install.sh" --project)

echo "Done! Project ready at: $PROJECT_DIR"
echo "Open '$PROJECT_DIR' in any AI coding tool and type:"
echo "  /todo <describe what you want to build>"
