#!/bin/bash
# Rollback to iteration 1
# Generated: 2025-11-14T21:04:59.791134

echo "🔄 Rolling back to iteration 1..."

cp results/H-002_testbed/iteration_001/code_snapshot/basic_extractor.py src/modules/
cp results/H-002_testbed/iteration_001/code_snapshot/graph_converter.py src/testbed/
cp results/H-002_testbed/iteration_001/code_snapshot/extraction_testbed.py src/testbed/

echo "✅ Rollback complete. Restart testbed to apply changes."
