import json
import time
import urllib.request
from statistics import mean, pstdev


def percentile(values, pct):
    if not values:
        return 0.0
    ordered = sorted(float(v) for v in values)
    if len(ordered) == 1:
        return ordered[0]
    pos = (len(ordered) - 1) * pct / 100.0
    lo = int(pos)
    hi = min(lo + 1, len(ordered) - 1)
    frac = pos - lo
    return ordered[lo] * (1 - frac) + ordered[hi] * frac


def summarize(records):
    if not records:
        raise ValueError("no benchmark records")
    ttft = [float(r.get("ttft_seconds", 0.0)) for r in records]
    tps = [float(r.get("tokens_per_second", 0.0)) for r in records]
    total = [float(r.get("total_seconds", 0.0)) for r in records]
    tokens = [int(r.get("completion_tokens", 0)) for r in records]
    return {
        "runs": len(records),
        "ttft_mean": mean(ttft),
        "ttft_p50": percentile(ttft, 50),
        "ttft_p95": percentile(ttft, 95),
        "tokens_per_second_mean": mean(tps),
        "tokens_per_second_p50": percentile(tps, 50),
        "tokens_per_second_stddev": pstdev(tps) if len(tps) > 1 else 0.0,
        "total_seconds_mean": mean(total),
        "completion_tokens_mean": mean(tokens),
    }


def markdown_comparison(items):
    rows = []
    for item in items:
        summary = item.get("summary", item)
        rows.append("| {name} | {ttft:.3f} | {tps:.2f} | {p95:.3f} | {runs} |".format(
            name=item.get("name") or item.get("model") or "unnamed",
            ttft=summary.get("ttft_p50", 0.0),
            tps=summary.get("tokens_per_second_mean", 0.0),
            p95=summary.get("ttft_p95", 0.0),
            runs=summary.get("runs", 0),
        ))
    return "\n".join([
        "| Benchmark | TTFT p50 (s) | Tokens/s mean | TTFT p95 (s) | Runs |",
        "| --- | ---: | ---: | ---: | ---: |",
    ] + rows)


def _sse_lines(response):
    data = b""
    while True:
        chunk = response.read(1)
        if not chunk:
            break
        data += chunk
        if chunk == b"\n":
            line = data.decode("utf-8", "replace").strip()
            data = b""
            if line.startswith("data:"):
                yield line[5:].strip()


def benchmark_chat_completion(base_url, model, prompt, max_tokens=128, timeout=120):
    url = base_url.rstrip("/") + "/chat/completions"
    payload = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": 0,
        "stream": True,
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    started = time.perf_counter()
    first = None
    pieces = 0
    chars = 0
    with urllib.request.urlopen(req, timeout=timeout) as response:
        for event in _sse_lines(response):
            if event == "[DONE]":
                break
            try:
                obj = json.loads(event)
            except json.JSONDecodeError:
                continue
            delta = (obj.get("choices") or [{}])[0].get("delta") or {}
            text = delta.get("content") or ""
            if text:
                if first is None:
                    first = time.perf_counter()
                pieces += 1
                chars += len(text)
    ended = time.perf_counter()
    first = first or ended
    completion_tokens = pieces
    generation_seconds = max(ended - first, 1e-9)
    return {
        "model": model,
        "ttft_seconds": first - started,
        "total_seconds": ended - started,
        "completion_tokens": completion_tokens,
        "completion_chars": chars,
        "tokens_per_second": completion_tokens / generation_seconds if completion_tokens else 0.0,
    }


def load_results(path):
    data = json.load(open(path, encoding="utf-8"))
    if isinstance(data, dict) and "records" in data:
        data.setdefault("summary", summarize(data["records"]))
        data.setdefault("name", path)
        return data
    if isinstance(data, list):
        return {"name": path, "records": data, "summary": summarize(data)}
    if isinstance(data, dict):
        data.setdefault("name", path)
        if "records" not in data and "summary" not in data:
            data["summary"] = summarize([data])
        return data
    raise ValueError("unsupported benchmark JSON")
