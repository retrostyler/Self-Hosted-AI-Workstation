# Self-Hosted AI Workstation

A GPU-powered personal AI workstation for running language models locally, experimenting with model serving, and accessing them through a browser interface. Designed to reduce dependence on paid inference APIs while retaining the option to use cloud providers when needed.

**[Watch the recorded walkthrough](https://drive.google.com/file/d/1ySLEu5-VC77qbfSXm1RnrxKlJImO9sKh/view?usp=sharing)**

## Problem and design goals

Hosted AI services are convenient, but recurring inference costs, data-handling requirements and limited model control can constrain experimentation. This project explores a local-first alternative using consumer hardware and existing open-source infrastructure.

- Serve multiple downloadable model choices through a common interface.
- Experiment with local inference speed and hardware constraints.
- Keep local access separate from optional remote and cloud access.
- Make setup and startup reproducible.

## System architecture

```mermaid
flowchart LR
    A[Local browser] --> B[Open WebUI / Docker]
    R[Authorized remote browser] -. Optional tunnel .-> B
    B --> C[Ollama runtime]
    C --> D[RTX 4060 GPU]
    B -. Optional cloud inference .-> E[Groq / OpenRouter]
```

| Component | Responsibility |
| --- | --- |
| Ollama | Local model management and inference |
| NVIDIA RTX 4060 | GPU acceleration with 8 GB VRAM |
| Open WebUI | Browser-based model selection and conversation interface |
| Docker | Isolated application runtime and persistent UI data |
| Cloudflare Tunnel | Optional remote access without router port forwarding |
| Groq / OpenRouter | Optional cloud inference and model access |

## Prototype observations

| Metric | Reported configuration or result |
| --- | --- |
| GPU | NVIDIA RTX 4060, 8 GB VRAM |
| Local generation speed | 40+ tokens/sec reported in the original project |
| Model catalog | 10+ model choices reported |
| Local inference API charges | No per-token provider charges |
| Remote access | Optional Cloudflare Tunnel |

The throughput figure is a prototype observation, not a reproducible benchmark. Results vary by model, quantization, prompt length, context size and runtime configuration. The model catalog describes available choices, not ten models loaded into GPU memory at the same time. Hardware, electricity and optional cloud API costs are separate.

## Example model catalog

| Model | Parameters | Typical use |
| --- | ---: | --- |
| Llama 3.1 | 8B | General instruction following |
| Mistral | 7B | General-purpose tasks |
| Phi-3 Mini | 3.8B | Lightweight inference |
| Code Llama | 7B | Coding assistance |
| Gemma 2 | 9B | Instruction following |
| DeepSeek Coder | 6.7B | Coding assistance |

Model availability, licenses and hardware requirements vary. Use the model variants appropriate to your workload.

## Local setup

Prerequisites: Windows 10/11, compatible NVIDIA drivers, [Ollama](https://ollama.com), and [Docker Desktop](https://www.docker.com/products/docker-desktop/).

### 1. Download models

With Ollama running:

```bash
ollama pull llama3.1
ollama pull mistral
ollama pull phi3
ollama pull codellama
```

### 2. Start Open WebUI

Run the following in a Bash-compatible shell:

```bash
docker run -d \
  -p 127.0.0.1:3000:8080 \
  --add-host=host.docker.internal:host-gateway \
  -e OLLAMA_BASE_URL=http://host.docker.internal:11434 \
  -v open-webui:/app/backend/data \
  --name open-webui \
  --restart always \
  ghcr.io/open-webui/open-webui:main
```

Open http://localhost:3000 and complete the initial account setup. If the UI cannot reach Ollama, check the host connection, firewall and runtime binding; avoid exposing the Ollama API directly to the public internet. For a repeatable deployment, pin a tested image release or digest rather than tracking a mutable tag.

### 3. Restart the local workstation

After the initial setup, ensure Docker Desktop and Ollama are running, then execute:

```bash
docker start open-webui
```

## Optional remote and cloud access

The prototype explored remote access via Cloudflare Tunnel and cloud model APIs in the same interface. Neither is required for local operation.

Before enabling remote access, configure authenticated access, restrict authorized users, review application permissions and disable unintended public signup. A tunnel provides connectivity, not automatic authorization. Keep provider keys outside source control and review provider data-handling terms: cloud-routed requests are no longer local-only.

## Agent reliability and evaluation lab

[Agent Reliability Lab](agent_lab/README.md) is a standalone synthetic tool-calling prototype with validated tool arguments, explicit approval scope, trace events, bounded execution and a repeatable evaluation suite. Run it with `python -m agent_lab` without API keys, or evaluate a supported local Ollama model. Scripted evaluation is not a live-model benchmark.

Launch the interactive local workspace with `python -m agent_lab.web` for durable evaluation history and explicit operator decisions.

## Additional engineering labs

- [Retrieval & grounding evaluation](rag_lab/README.md) — BM25 retrieval, exact evidence validation, abstention and labeled retrieval metrics.
- [Code review regression lab](review_lab/README.md) — read-only Python AST rules, stable finding fingerprints and baseline regression checks.

## Evaluation roadmap

A reproducible, local-only benchmark harness is included in [benchmark.py](benchmark.py). Run it with Ollama running and the selected models downloaded:

```bash
python benchmark.py --model llama3.1 --model mistral --runs 3 --hardware "RTX 4060 8GB" --output benchmark-results.json
python -m unittest discover -s tests -v
```

It records first-response-token latency, total response time, generation throughput from Ollama's evaluation metrics, load time, prompt and generated token counts, failure counts, medians and p95. Each model uses a warmup and fixed synthetic prompts; keep model tags, quantization and hardware comparable. No personal prompts or model-generated text are stored.

For a preview of the output format, see the [explicitly synthetic example report](examples/README.md). It contains fictional models and numbers, not measured performance.

Further evaluation dimensions:

| Dimension | Proposed measurement |
| --- | --- |
| Latency | Time to first token and end-to-end response time |
| Throughput | Generated tokens per second |
| Resources | Peak VRAM and system RAM |
| Quality | Fixed task prompts and explicit scoring criteria |
| Cost | Local electricity estimate versus API usage |

Record model version, quantization, hardware, context length and runtime version alongside each run. The benchmark harness implements the latency and throughput measurements. Peak memory, quality scoring and electricity cost remain proposed work. No actual hardware results have been recorded or independently verified for this revision.

## Project scope

This is an integration and deployment prototype built around existing AI infrastructure, not a newly trained foundation model. The repository documents the configuration and lessons from operating a local-first workstation.

[Back to portfolio](https://arhamaqeel.vercel.app/)
