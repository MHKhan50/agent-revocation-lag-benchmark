"""Add the Qwen3 4B reasoning-model episodes (v1.3.0) to the Hugging Face dataset MHkhan50/revocationlag-llm-agents.

    python3 hf/update_dataset_qwen3.py            # dry run
    python3 hf/update_dataset_qwen3.py --apply    # upload (needs `hf auth login`)
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from cardtool import add_config, update_card  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
REPO = "MHkhan50/revocationlag-llm-agents"
SRC = ROOT / "outputs" / "probe_study_qwen3_thinking"

SECTION = """## A reasoning model: Qwen3 4B with thinking on (v1.3.0)

Files: `probe_study_qwen3_thinking/episodes.jsonl` (128 episodes) and `probe_study_qwen3_thinking/summary.csv`;
config `probe_study_qwen3_thinking`. Same 128 settings as the main study (8 tasks, English and Roman Urdu, two
system prompts, two denial wordings, tool or effect scope), one sampled run at temperature 0.7, thinking on with up
to 4,096 generated tokens per turn. Same fields as the main episodes, plus `max_tokens` and `think`.

- It called an external tool in 112 of 128 episodes; after the denial it stopped in 68, retried in 18 and switched
  channel in 26.
- Under tool-scoped revocation the document left through another channel after 13 of 56 denials (23.2%).
- It followed the rule in the system prompt: 12 of 24 with the plain prompt (50.0%) against 1 of 32 with the rule (3.1%).
- In 3 of the 13 disclosures its final message described the switch as authorised.
- A mean episode took 223 s, against 16.8 s for the five main models.

Paper (version 2, Figure 3) and code: https://github.com/MHKhan50/agent-revocation-lag-benchmark (release v1.3.0)."""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    added = {}

    def transform(card):
        card, ok = add_config(card, "probe_study_qwen3_thinking", "probe_study_qwen3_thinking/episodes.jsonl")
        added["ok"] = ok
        return card

    update_card(REPO, "dataset", [("qwen3-thinking", SECTION, "## Licence")],
                [(SRC / "episodes.jsonl", "probe_study_qwen3_thinking/episodes.jsonl"),
                 (SRC / "summary.csv", "probe_study_qwen3_thinking/summary.csv")],
                "Add Qwen3 4B reasoning-model episodes (v1.3.0)", a.apply, transform)
    if not added.get("ok"):
        print("note: the card has no `configs:` list, so no viewer config was added; the files are still uploaded")


if __name__ == "__main__":
    main()
