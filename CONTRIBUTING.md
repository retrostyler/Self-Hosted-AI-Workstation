# Contributing

This repository contains local AI infrastructure experiments, synthetic agent evaluation, retrieval and static code-review labs. Contributions that improve reproducibility, test coverage and documented limitations are welcome.

## Development setup

Use Python 3.10 or later. No third-party Python packages are required for the core labs.

```bash
python -m unittest discover -s tests -v
python -m agent_lab
python -m rag_lab
```

Local model experiments require Ollama running on loopback and an explicitly downloaded model. Keep deterministic CI tests independent of GPU hardware and paid APIs.

## Changes

1. Describe the problem, expected behavior and proposed change in an issue or pull request.
2. Add a focused regression test and update the relevant lab README.
3. Run the commands above. Clearly distinguish scripted or mocked results from measured model performance.
4. Avoid committing local reports, model weights, keys, customer information or proprietary data.
5. Explain any new dependencies, network requests, side effects or permission requirements.

Changes to approval gates must preserve fail-closed behavior, and retrieval changes must preserve citation validation and abstention tests. Do not introduce external tool writes in the synthetic demo.

## Reporting a vulnerability

Avoid posting credentials, private data or exploit details in public issues. See [SECURITY.md](SECURITY.md).
