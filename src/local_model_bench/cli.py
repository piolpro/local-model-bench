import argparse
import json
import sys

from .core import benchmark_chat_completion, load_results, markdown_comparison, summarize


def main(argv=None):
    parser = argparse.ArgumentParser(prog="local-model-bench")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run")
    run.add_argument("--base-url", required=True)
    run.add_argument("--model", required=True)
    run.add_argument("--prompt", required=True)
    run.add_argument("--runs", type=int, default=3)
    run.add_argument("--max-tokens", type=int, default=128)
    run.add_argument("--output")
    compare = sub.add_parser("compare")
    compare.add_argument("files", nargs="+")
    compare.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.command == "run":
        records = [benchmark_chat_completion(args.base_url, args.model, args.prompt, args.max_tokens) for _ in range(args.runs)]
        result = {"name": args.model, "model": args.model, "records": records, "summary": summarize(records)}
        text = json.dumps(result, indent=2)
        if args.output:
            open(args.output, "w", encoding="utf-8").write(text + "\n")
        print(text)
        return 0
    items = [load_results(path) for path in args.files]
    if args.json:
        print(json.dumps(items, indent=2))
    else:
        print(markdown_comparison(items))
    return 0

if __name__ == "__main__":
    sys.exit(main())
