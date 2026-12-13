# local-model-bench

Benchmark local OpenAI-compatible LLM servers with evidence-first latency and throughput reports.

![CI](https://github.com/piolpro/local-model-bench/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

`local-model-bench` measures time to first token, generation throughput, latency percentiles and run-to-run variance for llama.cpp, Ollama, vLLM and other OpenAI-compatible local servers. It emits machine-readable JSON and direct Markdown comparison tables.

## Features

- Streaming TTFT and tokens/sec measurement
- Repeat runs with percentile and variance summaries
- Direct Markdown comparison tables for models, quantizations and servers
- Zero runtime dependencies

## Install

```bash
pip install .
```

For development, clone the repository and run it directly:

```bash
python -m pip install -e .
```

## Quick start

```bash
local-model-bench run --base-url http://127.0.0.1:8080/v1 --model local --prompt "Explain KV cache" --runs 5 --output q4.json
local-model-bench compare q4.json q5.json q8.json
```

## Test

```bash
python -m unittest discover -s tests -v
```

The core library uses only the Python standard library unless explicitly documented otherwise.

## License

MIT. See [LICENSE](LICENSE).
