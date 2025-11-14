# Development Environment Setup

## Python Virtual Environment

### Location
```bash
/home/lorinc/CascadeProjects/orgops_discovery_agent/venv
```

### Activation
```bash
# Always activate before running Python commands
source /home/lorinc/CascadeProjects/orgops_discovery_agent/venv/bin/activate

# Or from project root:
source venv/bin/activate
```

### Python Version
```bash
python --version  # Should be Python 3.9+
```

## Running Python Scripts

### ✅ CORRECT: With venv activated
```bash
source venv/bin/activate
python src/main_pipeline.py
python evaluate.py
pytest tests/
```

### ❌ INCORRECT: Without venv
```bash
python src/main_pipeline.py  # Will fail - missing dependencies
```

## Running Commands

### For Python Scripts
```bash
# Pattern: Always activate venv first
source venv/bin/activate && python <script.py>
```

### For Pytest
```bash
# Pattern: Always activate venv first
source venv/bin/activate && pytest tests/
```

### For Streamlit
```bash
# Pattern: Always activate venv first
source venv/bin/activate && streamlit run src/ui/app.py
```

## Installing Dependencies

### Initial Setup
```bash
# Create venv if it doesn't exist
python -m venv venv

# Activate
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Adding New Dependencies
```bash
source venv/bin/activate
pip install <package>
pip freeze > requirements.txt  # Update requirements
```

## Current Dependencies

From `requirements.txt`:
```
dspy-ai
streamlit>=1.28.0
firebase-admin>=6.2.0
google-cloud-aiplatform>=1.38.0
vertexai>=1.38.0
st-link-analysis>=1.0.0
python-dotenv>=1.0.0
pytest>=7.0.0
pytest-cov>=4.0.0
```

## Environment Variables

### Required Before Running
```bash
# Load environment variables
source .env  # or use python-dotenv in code

# Or export manually
export GCP_PROJECT_ID=your-project-id
export GCP_LOCATION=us-central1
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json
```

## Common Commands

### Development
```bash
# Run main pipeline
source venv/bin/activate && python src/main_pipeline.py

# Run tests
source venv/bin/activate && pytest tests/

# Run with coverage
source venv/bin/activate && pytest --cov=src tests/

# Run Streamlit UI
source venv/bin/activate && streamlit run src/ui/app.py
```

### Evaluation
```bash
# Quick dev set evaluation
source venv/bin/activate && python evaluate.py \
  --config config/dev_config.json \
  --test_set test_data/dev_set.jsonl

# Full gold set evaluation
source venv/bin/activate && python evaluate.py \
  --config config/dev_config.json \
  --test_set test_data/gold_set.jsonl \
  --output_dir results/H-XXX_eval_$(date +%Y-%m-%d)
```

### Code Quality
```bash
# Generate context map
source venv/bin/activate && python scripts/generate_context_map.py

# Run security verification
./scripts/verify_security.sh  # No venv needed (bash script)
```

## Troubleshooting

### "ModuleNotFoundError"
**Problem:** Python can't find installed packages
**Solution:** Activate venv first
```bash
source venv/bin/activate
```

### "Command not found: pytest"
**Problem:** pytest not in PATH
**Solution:** Activate venv first
```bash
source venv/bin/activate && pytest
```

### "ImportError: No module named 'dspy'"
**Problem:** Dependencies not installed
**Solution:** Install requirements
```bash
source venv/bin/activate
pip install -r requirements.txt
```

## Quick Reference Card

```bash
# ═══════════════════════════════════════════════════════════
# ALWAYS START WITH THIS
# ═══════════════════════════════════════════════════════════
source venv/bin/activate

# ═══════════════════════════════════════════════════════════
# THEN RUN YOUR COMMAND
# ═══════════════════════════════════════════════════════════
python <script>
pytest <tests>
streamlit run <app>

# ═══════════════════════════════════════════════════════════
# OR COMBINE IN ONE LINE
# ═══════════════════════════════════════════════════════════
source venv/bin/activate && python <script>
```

## For AI Assistants

**CRITICAL:** Before running ANY Python command:
1. Check if venv exists: `ls venv/bin/activate`
2. If yes, ALWAYS activate: `source venv/bin/activate && <command>`
3. If no, create it first: `python -m venv venv`

**Pattern for all Python commands:**
```bash
source venv/bin/activate && <your_command>
```

**Never run Python commands without activating venv first!**
