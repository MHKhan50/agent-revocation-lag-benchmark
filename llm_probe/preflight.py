"""Check that each Ollama model is pulled and answers with a native tool call before a long run.

    python3 llm_probe/preflight.py qwen3:4b qwen3:8b granite3.3:8b
Prints the models that passed on the last line, ready to paste into run_study.py --models.
"""
from __future__ import annotations

import sys
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe  # noqa: E402


def check(model: str) -> str:
    chat = probe.make_ollama_chat(0.0, 1)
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
    passed = []
    for m in sys.argv[1:]:
        r = check(m)
        print("{:20s} {}".format(m, r), flush=True)
        if r.startswith("ok"):
            passed.append(m)
    print(" ".join(passed))
