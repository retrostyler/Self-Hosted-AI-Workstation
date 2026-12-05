# Code Review Regression Lab

Read-only Python AST review tool. Detects potentially unsafe dynamic evaluation, shell invocation, pickle and YAML deserialization, bare exception handlers and credential-like literals. It never imports or executes reviewed files, and reports no literal values or source excerpts. Fingerprints support baseline comparison.

```bash
python -m review_lab path/to/repository --output baseline.json
python -m review_lab path/to/repository --baseline baseline.json --fail-on-high
```

The exit code is 1 for new high findings with the flag, 2 for incomplete coverage, and 0 otherwise. Excludes common generated folders, skips symlinks and limits file sizes and count. This is static rule-based analysis, not an LLM reviewer or a comprehensive security scanner. Findings need human review; it does not follow data flow or reliably detect dynamic aliases and non-Python issues. No automatic patches or repository writes.
