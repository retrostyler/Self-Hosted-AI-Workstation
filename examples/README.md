# Illustrative benchmark report — synthetic data only

**Not measured.** These fictional model names and values demonstrate the benchmark JSON format and summary calculations. No GPU or model was executed, and the numbers must not be used as measured performance or a claim about any real model.

| Fictional model | Median tokens/s | Median first token (ms) | P95 end-to-end (ms) | Example runs |
| --- | ---: | ---: | ---: | ---: |
| example-small-model | 56 | 320 | 2590.61 | 9/9 |
| example-medium-model | 39 | 490 | 3715 | 9/9 |
| example-large-model | 24 | 720 | 6018.33 | 9/9 |

[Full fictional run data](benchmark-example.json). Nine synthetic rows per example model illustrate the report structure. P95 is the nearest-rank value, matching the benchmark implementation. Success counts are fixture values, not empirical reliability results.

## Replace with actual evidence

Run the benchmark against downloaded Ollama model tags on the target workstation. Record model digest or exact tag, quantization, GPU, driver/runtime, operating system and benchmark settings. Keep real results separate from this fixture and label the provenance of each run.

```bash
python benchmark.py --model llama3.1 --model mistral --runs 3 --hardware "RTX 4060 8GB" --output benchmark-results.json
``

No measured hardware figures or model evaluation scores have been added by this example.
