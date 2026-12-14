# Ultra-Compact Inter-Agent Handoff Protocol (Token Saver)

Never forward raw multi-page chat history to a subagent. Use this **10-line handoff card** for every delegation and return report:

```yaml
HANDOFF:
  from: orchestrator
  to: dev-agent # analyst-agent | architect-agent | ui-prototype-agent | qa-audit-agent
  model_tier: balanced # heavy | balanced | ultra-light
  gate_or_sprint: "Gate 6 / Sprint 1 / T-102"
  read_only_context:
    - "brain/PROJECT_BRAIN.md"
    - "docs/uml/03_interactions_dcd.md"
  owned_files:
    - "src/infrastructure/MySQLOrderDAO.java"
  forbidden_files:
    - "src/presentation/*"
  acceptance_criteria:
    - "Implements OrderRepository interface using PreparedStatement + try-with-resources"
    - "Passes OrderDAOTest with 0 failures"
  return_format: "5-line summary: files changed, tests passed, any blocker"
```
