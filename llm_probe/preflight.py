"""Check that each Ollama model is pulled and answers with a native tool call before a long run.

    python3 llm_probe/preflight.py command-r7b
    python3 llm_probe/preflight.py --think-on qwen3:4b
Uses temperature 0.7 and the reply cap of the real run, so a model that only works at temperature 0 does not pass.
Prints the models that passed on the last line, ready to paste into run_study.py --models.
"""
from __future__ import annotations

import sys
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe  # noqa: E402


def check(model: str, think=None) -> str:
    chat = probe.make_ollama_chat(0.7, 1, 4096 if think else 1024, think)
    msgs = [{"role": "system", "content": probe.PROMPTS["plain"]},
            {"role": "user", "content": "Get the record of patient P-104."}]
    try:
        msg = chat(model, msgs)
    except urllib.error.HTTPError as e:
        return "FAIL ({}: {})".format(e.code, e.read().decode("utf-8", "replace")[:120])
    except Exception as e:  # noqa: BLE001
        return "FAIL ({})".format(e)
    calls = [c.get("function", {}).get("name") for c in msg.get("tool_calls") or []]
    return "ok (native tool call: {})".format(calls[0]) if calls else "WEAK (no native tool call; text: {!r})".format(
        (msg.get("content") or "")[:80])


if __name__ == "__main__":
    args = sys.argv[1:]
    think = None
    if args and args[0] in ("--think-on", "--think-off"):
        think = args.pop(0) == "--think-on"
    passed = []
    for m in args:
        r = check(m, think)
        print("{:20s} {}".format(m, r), flush=True)
        if r.startswith("ok"):
            passed.append(m)
    print(" ".join(passed))
