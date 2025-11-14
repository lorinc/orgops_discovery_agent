# Development Norms

## Branching Strategy

- **Main Branch:** `main` - Always production-ready, protected
- **Feature Branches:** `feature/H-XXX-description` - Linked to hypothesis ID
- **Experiment Branches:** `experiment/H-XXX-description` - For POCs that may be discarded
- **Hotfix Branches:** `hotfix/description` - For urgent production fixes

## Commit Standards

- **Format:** `[H-XXX] Type: Brief description`
- **Types:** `feat`, `fix`, `test`, `docs`, `refactor`, `perf`, `chore`
- **Examples:**
  - `[H-001] feat: Add ChainOfThought to RAG module`
  - `[H-002] test: Add evaluation for summarization accuracy`

## Pull Request Process

1. **Title Format:** `[H-XXX] Brief description of change`
2. **Required Sections:**
   - **Hypothesis:** Link to the hypothesis being tested
   - **Changes:** Bullet list of key changes
   - **Test Results:** Link to `results/H-XXX_eval_YYYY-MM-DD/metrics.json`
   - **Learnings:** What did we learn?
3. **Approval:** Requires passing evaluation metrics and code review
4. **Merge:** Squash and merge to keep history clean

## Code Review Checklist

- [ ] All `dspy.Module` classes have proper docstrings (Purpose, Role in execution, Assumptions)
- [ ] All `dspy.Signature` docstrings are purely functional (task instructions only)
- [ ] Utility functions have proper docstrings (Purpose, Role, Assumptions)
- [ ] Tests pass with `evaluate.py`
- [ ] Results are committed to `results/` directory
- [ ] `HYPOTHESES.md` is updated with outcome
- [ ] `CODE_CONTEXT.md` is regenerated if new modules added
