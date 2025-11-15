#!/bin/bash
# Run H-002 Extraction Testbed
# Human-in-the-loop development with chat + graph visualization

cd "$(dirname "$0")"

echo "🧪 Starting H-002 Extraction Testbed..."
echo ""
echo "Layout: Chat (33%) | Graph Visualization (66%)"
echo "Audit Trail: results/H-002_testbed/iteration_NNN/"
echo ""

# Activate venv and run
source venv/bin/activate && streamlit run src/testbed/extraction_testbed.py
