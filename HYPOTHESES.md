# Hypothesis Log

**Purpose:** The R&D plan. Each hypothesis represents an assumption to be tested.

---

## Active Hypotheses

### H-001: Multi-Intent Conversational Agent with Triage-Act-Synthesize Pattern

**Hypothesis:** We believe that decomposing user utterances into multiple intents (sentiment, corrections, complaints, queries) through a Triage → Act → Synthesize pipeline will enable robust handling of complex, emotionally-charged prompts while maintaining LLM flexibility because it provides structured reasoning without rigid if/else logic.

**POC Branch/Commit:** `feature/H-001-multi-intent-agent`

**Test Plan:**
- Metric to measure: Combined score (model correctness + LLM-judged response quality)
- Test set: `test_data/dev_set.jsonl` (initial), then `test_data/gold_set.jsonl`
- Success criteria: 
  - 100% model update correctness on factual corrections
  - ≥0.8 LLM-judged response quality score
  - Graceful handling of multi-intent prompts (sentiment + correction + complaint)

**Status:** In Progress

**Outcome:** [To be filled after evaluation]
- **Result:** 
- **Metrics:** 
- **Actionable Lesson:**

---

## Completed Hypotheses

*Move completed hypotheses here for historical reference*

---

## Template for New Hypothesis

```markdown
### H-XXX: [Title]

**Hypothesis:** We believe that [change] will [outcome] because [reasoning].

**POC Branch/Commit:** 

**Test Plan:**
- Metric to measure:
- Test set:
- Success criteria:

**Status:** Pending

**Outcome:**
- **Result:**
- **Metrics:**
- **Actionable Lesson:**
```
