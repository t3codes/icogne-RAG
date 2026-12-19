# Evaluation

The repository contains contract tests, not fabricated quality metrics. A production evaluation should provide a golden set with relevant chunk IDs and references, then compute recall@k, MRR, nDCG, citation support, abstention risk, and cache error rate. `make bench` intentionally refuses to print numbers until that data exists.
