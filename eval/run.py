"""Evaluate a model on one or more tasks with vLLM and save every response."""

import argparse
import json
import time
from pathlib import Path

from common import grade, summarize, table
from tasks import TASKS

PROMPT_TOKENS = 1024  # room for the prompt on top of --max-tokens


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument("--model", default="Qwen/Qwen3-0.6B")
    parser.add_argument("--tasks", nargs="+", default=list(TASKS), choices=list(TASKS))
    parser.add_argument("--levels", nargs="+", type=int, help="levels to run (all if not set)")
    parser.add_argument("--problems", type=int, default=50, help="problems per level")
    parser.add_argument("--samples", type=int, default=8, help="responses per problem")
    parser.add_argument("--thinking", action="store_true", help="turn on thinking in models that support it")
    parser.add_argument("--max-tokens", type=int, default=4096, help="longest response, thinking included")
    parser.add_argument("--temperature", type=float, help="model default if not set")
    parser.add_argument("--top-p", type=float, help="model default if not set")
    parser.add_argument("--top-k", type=int, help="model default if not set")
    parser.add_argument("--gpu-memory", type=float, default=0.85, help="fraction of the GPU memory to use")
    parser.add_argument("--out", type=Path, required=True, help="output path without extension")
    args = parser.parse_args()

    problems = [
        TASKS[task].generate(level, seed)
        for task in args.tasks
        for level in TASKS[task].LEVELS
        if args.levels is None or level in args.levels
        for seed in range(args.problems)
    ]
    if not problems:
        parser.error("no problems to run: check --levels and --problems")

    import vllm  # slow to import, so it comes after checking the arguments

    llm = vllm.LLM(
        args.model,
        max_model_len=args.max_tokens + PROMPT_TOKENS,
        gpu_memory_utilization=args.gpu_memory,
        seed=0,
    )
    params = llm.get_default_sampling_params()
    params.n = args.samples
    params.max_tokens = args.max_tokens
    params.seed = 0
    for name in ("temperature", "top_p", "top_k"):
        if (value := getattr(args, name)) is not None:
            setattr(params, name, value)

    start = time.perf_counter()
    outputs = llm.chat(
        [[{"role": "user", "content": p["prompt"]}] for p in problems],
        params,
        chat_template_kwargs={"enable_thinking": args.thinking},
    )
    generation = time.perf_counter() - start

    start = time.perf_counter()
    rows = [
        grade({
            "task": problem["task"],
            "level": problem["level"],
            "seed": problem["seed"],
            "sample": i,
            "tokens": len(response.token_ids),
            "truncated": response.finish_reason == "length",
            "text": response.text,
        })
        for problem, output in zip(problems, outputs)
        for i, response in enumerate(output.outputs)
    ]
    verification = time.perf_counter() - start

    summary = summarize(rows)
    report = {
        "config": {
            "model": args.model,
            "thinking": args.thinking,
            "problems": args.problems,
            "samples": args.samples,
            "max_tokens": args.max_tokens,
            "temperature": params.temperature,
            "top_p": params.top_p,
            "top_k": params.top_k,
            "vllm": vllm.__version__,
        },
        "generation_seconds": round(generation, 1),
        "verification_seconds": round(verification, 3),
        "summary": summary,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(f"{args.out}.jsonl", "w") as f:
        f.writelines(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
    Path(f"{args.out}.json").write_text(json.dumps(report, indent=2) + "\n")

    print(f"\n{table(summary)}\n")
    print(f"{len(rows)} responses in {generation:.0f} s, checked in {verification:.2f} s. Saved to {args.out}.jsonl")


if __name__ == "__main__":
    main()
