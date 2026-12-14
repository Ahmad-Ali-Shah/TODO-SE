# Code Formatting & Naming Style Profile

Every developer has their own coding voice. Before `dev-agent` writes the first line of code in **Gate 6**, the swarm locks the user's **Code Formatting Profile** into `brain.md` and enforces it strictly across every file and QA audit!

---

## 1. Quick Plain-English Style Question (Asked Once Before Coding)

`client-liaison` or `orchestrator` asks in one short message:

> *"Before we write code, how do you like your code to look? Pick a preset (or tell me your own style):"*
> 1. **Clean `camelCase` (Default):** Full descriptive `camelCase` variables (`orderTotal`, `studentList`), `PascalCase` classes, 4-space indent, same-line `{` braces, short self-explanatory functions, minimal "why" comments.
> 2. **Compact / Short-Var Style:** Short clean local variables (`s`, `p`, `amt`, `list`) inside small methods while keeping clear class & method names (`Sale`, `getTotal()`).
> 3. **Python / Systems `snake_case`:** `order_total`, `student_list`, 2 or 4-space indent.
> 4. **Custom Profile:** User specifies exact naming, brace style (`same-line` vs `next-line`), indent width, and comment density.

---

## 2. Exact Rules Saved to `brain.md`

```yaml
CODE_STYLE_PROFILE:
  variable_naming: "full_camelCase"   # full_camelCase | short_concise | snake_case | custom
  class_naming: "PascalCase"          # e.g., OrderController, SalesLineItem
  method_naming: "camelCase"          # e.g., calculateTotal(), findById()
  constant_naming: "UPPER_SNAKE_CASE" # e.g., MAX_RETRIES, DB_URL
  indentation: "4 spaces"             # 2 spaces | 4 spaces | tabs
  brace_style: "K&R (same line)"      # K&R (same line) | Allman (next line)
  comment_style: "minimal_why_only"   # none | minimal_why_only | javadoc_public
  coding_tone: "clean_direct"         # clean_direct (no over-engineered bloat) | enterprise_verbose
  strict_enforcement: true            # qa-audit-agent rejects style violations!
```

---

## 3. Concrete Side-by-Side Comparison

### Preset A — `full_camelCase` (Descriptive & Readable)
```java
public double calculateOrderTotal(List<OrderLine> orderLines) {
    double totalAmount = 0.0;
    for (OrderLine currentLine : orderLines) {
        totalAmount += currentLine.getSubtotal();
    }
    return totalAmount;
}
```

### Preset B — `short_concise` (Compact Local Names)
```java
public double getTotal(List<OrderLine> lines) {
    double sum = 0.0;
    for (OrderLine l : lines) {
        sum += l.getSubtotal();
    }
    return sum;
}
```

---

## 4. Universal Anti-Slop Formatting Rules (Always Enforced)
1. **Zero Textbook Lecture Comments:** Never write obvious noise like `// Loop through the list` or `// Initialize sum to 0`. Only comment *non-obvious business rules or constraints*.
2. **Respect Teammate Files:** Format **only** the files owned by the current Sprint ticket — never auto-reformat untouched files and pollute Git diffs.
3. **QA Enforcement (`qa-audit-agent`):** Every sprint ticket is checked against `CODE_STYLE_PROFILE` in `brain.md` before passing the Admin Checkpoint.
