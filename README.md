# DSPy Project

## Overview

[Describe what this DSPy application does]

## Architecture

[High-level description of the pipeline]

## Setup

### Prerequisites

- Python 3.9+
- OpenAI API key (or other LLM provider)

### Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install dspy-ai openai

# Set up environment variables
export OPENAI_API_KEY="your-api-key-here"
```

### Initial Setup

```bash
# Generate the code context map
python scripts/generate_context_map.py
```

## Usage

### Running the Application

```bash
python src/main_pipeline.py
```

### Running Evaluations

```bash
# Quick test with dev set
python evaluate.py --config config/dev_config.json --test_set test_data/dev_set.jsonl

# Full evaluation with gold set
python evaluate.py \
  --config config/dev_config.json \
  --test_set test_data/gold_set.jsonl \
  --output_dir results/H-XXX_eval_$(date +%Y-%m-%d)
```

## Development Workflow

See `.project_dev/DEV_NORMS.md` for branching and commit standards.

See `.project_dev/TDD_PROCESS.md` for the test-driven development process.

See `HYPOTHESES.md` for the current R&D plan and experiment history.

## Project Structure

```
.
├── .project_dev/          # AI context and development norms
├── config/                # Configuration files
├── logs/                  # Local debug logs (gitignored)
├── results/               # Evaluation results (version controlled)
├── scripts/               # Automation scripts
├── src/                   # Application source code
├── test_data/             # Test datasets
├── evaluate.py            # Main evaluation harness
├── HYPOTHESES.md          # R&D hypothesis log
└── README.md              # This file
```

## Contributing

1. Create a new hypothesis in `HYPOTHESES.md`
2. Create a feature branch: `feature/H-XXX-description`
3. Follow TDD process in `.project_dev/TDD_PROCESS.md`
4. Run full evaluation and commit results
5. Update hypothesis with outcomes
6. Create pull request with test results

## License

[Your license here]
