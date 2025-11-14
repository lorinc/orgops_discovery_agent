# Test-Driven Development Process

## Philosophy

For DSPy applications, "testing" means **evaluation against a gold set**. The primary test is: "Does this change improve the metrics on our evaluation dataset?"

## The TDD Loop

### 1. Write the Test First

Before implementing any feature:
1. Add new test cases to `test_data/dev_set.jsonl`
2. Define expected behavior in `dspy.Example` format
3. Update `evaluate.py` to include the new metric

### 2. Run and Fail

```bash
python evaluate.py --config config/dev_config.json --test_set test_data/dev_set.jsonl
```

Expected: The test should fail or show poor metrics.

### 3. Implement the Feature

- Write minimal code to pass the test
- Follow `DOC_STANDARDS.md` for all docstrings
- Consult `CODE_CONTEXT.md` to avoid reimplementing existing logic

### 4. Run and Pass

```bash
python evaluate.py --config config/dev_config.json --test_set test_data/dev_set.jsonl
```

Expected: Metrics improve or test passes.

### 5. Full Evaluation

Run against the full gold set:

```bash
python evaluate.py --config config/dev_config.json \
  --test_set test_data/gold_set.jsonl \
  --output_dir results/H-XXX_eval_$(date +%Y-%m-%d)
```

### 6. Commit Results

```bash
git add results/H-XXX_eval_YYYY-MM-DD/
git commit -m "[H-XXX] test: Full evaluation results"
```

## What Defines a "Pass"?

1. **Functional:** Code runs without errors
2. **Metric Improvement:** Key metrics meet or exceed baseline
3. **No Regression:** Performance on existing tests doesn't degrade
4. **Reproducible:** Same commit produces identical results

## Red Flags

- **Overfitting:** Great on dev_set but poor on gold_set
- **Latency Creep:** Accuracy improves but response time degrades
- **Prompt Brittleness:** Small input changes cause failures
