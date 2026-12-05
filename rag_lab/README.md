# Retrieval & Grounding Evaluation Lab

A dependency-free baseline for testing evidence retrieval, exact quotations, citation validity and abstention. It uses a synthetic business-policy corpus and BM25 lexical retrieval. No API keys or personal data.

```bash
python -m rag_lab --k 3
```

The JSON report includes recall@k, mean reciprocal rank, citation validity and expected-answer outcomes. Exact quotes must belong to a retrieved document. The baseline deliberately extracts text instead of inventing an answer; the evaluation additionally checks expected evidence. Quote validity does not prove semantic relevance, completeness or general hallucination resistance.

Optional local-model mode: `python -m rag_lab --model YOUR_LOCAL_MODEL_TAG`. It asks Ollama to select exact supporting quotations, rejects unverifiable evidence and records model failures separately. No paid API, embeddings, vector database, LLM judge or free-form generated answer is included. The small labeled corpus is a reproducible starting point, not a general benchmark. Expand with held-out documents, adversarial queries, chunking variants and local model comparisons. Actual LLM scores require a local run.
