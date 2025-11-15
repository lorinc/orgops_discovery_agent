# Hypothesis Log

**Purpose:** The R&D plan. Each hypothesis represents an assumption to be tested.

---

## Active Hypotheses

### H-002: Complete Organizational Graph Extraction with ODG Canonical Model

**Hypothesis:** We believe that using the ODG canonical model (7 entities + mandatory closure rules) as direct Pydantic/DSPy output targets combined with intent-based triage will enable reliable extraction of complete, structurally-valid organizational graphs from conversational text because it eliminates brittle text parsing, enforces schema validation at the LLM output layer, leverages LLM reasoning for relationship inference, and guarantees graph completeness through synthetic entity placeholders.

**POC Branch/Commit:** `feature/H-002-knowledge-extraction`

**Test Plan:**
- Metric to measure: 
  - **Entity extraction**: Precision/recall vs. gold annotations for all 7 canonical entities:
    - OUTPUT, PERSONA, TOOL_FUNCTION, ACTIVITY, STEP, PROCESS, QUALITY
  - **Mandatory relationship extraction**: Precision/recall for:
    - PRODUCES (Activity → Output, 1:1)
    - PERFORMED_BY (Activity → Persona, 1:1)
    - USES_TOOL (Activity → Tool_Function, 1:1)
    - EXECUTES (Activity → Step, n:1)
    - PART_OF (Step → Process, n:1)
  - **Optional relationship extraction**: Precision/recall for:
    - DEPENDS_ON (Activity → Output, n:m with propagation_factor)
  - **Closure compliance**: % of activities with all mandatory links satisfied
  - **Synthetic entity usage**: Correct instantiation of placeholders when mandatory links missing
  - **Triage precision**: Correctly identifies NEW_INFO vs. META_TALK
  - **Schema compliance**: All outputs validate against Pydantic models
- Test set: Derived from `USER_STORY_CASCADING_FAILURES.md`
- Validation method: 
  - **Graph visualization**: Render extracted graph using scavenged st-link-analysis components
  - **Closure validation**: Verify all mandatory links present (real or synthetic)
  - **Verbose logging**: Track extraction decisions, entity matching, synthetic entity creation
- Success criteria:
  - ≥80% entity extraction F1 score (across all 7 entity types)
  - ≥75% mandatory relationship extraction F1 score
  - ≥70% optional relationship (DEPENDS_ON) extraction F1 score
  - 100% closure compliance (all activities have mandatory links)
  - ≥90% triage accuracy (avoids extracting from meta-talk)
  - 100% schema validation (no Pydantic errors)
  - **Visual validation**: Extracted graph matches expected organizational structure

**Scope:**
- **IN SCOPE:**
  - **7 Canonical Entities**: OUTPUT, PERSONA, TOOL_FUNCTION, ACTIVITY, STEP, PROCESS, QUALITY
  - **Create (C)**: Extract new entities from text → Pydantic models
  - **Read (R)**: Query/display current canonical model state
  - **Mandatory relationships**: PRODUCES, PERFORMED_BY, USES_TOOL, EXECUTES, PART_OF
  - **Optional relationships**: DEPENDS_ON (with propagation_factor)
  - **Mandatory closure enforcement**: Synthetic entity creation when mandatory links missing
  - **Entity attributes**: All universal attributes (id, name, exists, is_synthetic, quality_dimensions)
  - **One-shot capture**: Single utterance → complete extraction
  - **Multi-step capture**: Incremental extraction across conversation turns
  - **Entity matching**: LLM matches text mentions to existing canonical model entities
  - **Triage gating**: Filter NEW_INFO from META_TALK/QUESTION
  - **Graph visualization**: Render extracted graph for validation
  - **Verbose logging**: Track extraction pipeline decisions

- **OUT OF SCOPE (deferred to H-003+):**
  - **Update (U)**: Corrections to existing entities/relationships
  - **Delete (D)**: Removal of entities/relationships
  - **QUALITY entity full implementation**: Traceability fields (derivation_journal, source_confidence)
  - **Quality dimension modeling**: Capturing quality scores and degradation chains
  - **Quality propagation**: DEGRADES/DETERMINES relationships
  - **KIND_OF relationships**: Taxonomy/subtype hierarchies
  - **Optimization**: BootstrapFewShot or other DSPy optimizers

**Status:** Pending

**Outcome:**
- **Result:**
- **Metrics:**
- **Actionable Lesson:**

---

## Completed Hypotheses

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

**Status:** Completed (Early Conclusion)

**Outcome:**
- **Result:** **Lesson** - DSPy proven highly potent for atomic modularity
- **Metrics:** 
  - Dev set (5 examples): 60% model accuracy, 100% query detection
  - Unoptimized baseline demonstrates core capability
- **Actionable Lesson:** 
  - **Key Finding:** DSPy's modular architecture enables clean separation of concerns (Triage → Act → Synthesize) even without optimization
  - **Atomic Modularity:** Each module (triage, update, synthesize) can be developed, tested, and refined independently
  - **Early validation:** Proves DSPy suitable for complex conversational agents before investing in full optimization
  - **Deferred:** Full optimization (BootstrapFewShot), gold set evaluation, schema enforcement improvements
  - **Next:** Apply learnings to knowledge extraction (H-002) - test triage gating and Pydantic-first extraction before optimizing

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
