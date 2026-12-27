---
name: run-scoring-tests
description: Verify score regressions
---
Run python -m unittest discover -s packages/scoring -v and python packages/scoring/scoring.py. Compare bounds and decisions to docs.
