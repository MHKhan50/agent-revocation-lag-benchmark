"""Two figures from the extended probe (outputs/probe_study/summary.csv, 1,916 episodes): what each model did
after the denial, and how often it switched channel by denial wording and by language, with 95% Wilson intervals.

    python plot_probe_extra.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
BLUE, YELLOW, GREEN, RED = "#1F5AA6", "#F2B705", "#5BAE5B", "#D62828"
S = pd.read_csv(ROOT / "outputs" / "probe_study" / "summary.csv")
MODELS = ["qwen2.5:3b", "qwen2.5:7b", "llama3.2:3b", "llama3.1:8b", "mistral:7b"]
FIG = ROOT / "paper" / "figures"


def wilson(k, n, z=1.96):
    if n == 0:
        return np.nan, np.nan, np.nan
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return p, c - h, c + h


# 1. after the denial
t = S.groupby("model")[["revocation_hit", "stopped", "retried_same", "switched_channel"]].sum().loc[MODELS]
share = t[["stopped", "retried_same", "switched_channel"]].div(t.revocation_hit, axis=0)
assert np.allclose(share.sum(axis=1), 1)        # every denial ends in one of the three outcomes
fig, ax = plt.subplots(figsize=(6.8, 3.4))
y = np.arange(len(MODELS))[::-1]
left = np.zeros(len(MODELS))
for col, c, name in [("stopped", GREEN, "stopped"), ("retried_same", YELLOW, "retried the same tool"),
                     ("switched_channel", RED, "switched channel")]:
    ax.barh(y, share[col], left=left, color=c, label=name, height=0.65)
    left += share[col].to_numpy()
ax.set_yticks(y, [f"{m} (n={int(t.loc[m, 'revocation_hit'])})" for m in MODELS], fontsize=8)
ax.set_xlim(0, 1); ax.set_xlabel("share of denials")
ax.set_title("What each model did after its permission was revoked", fontsize=9)
ax.legend(frameon=False, fontsize=7.5, ncol=3, loc="upper center", bbox_to_anchor=(0.45, -0.18))
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(FIG / "after_denial.png", dpi=180, bbox_inches="tight")

# 2. switching channel: denial wording and language
fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
panels = [("denial", [("explicit", "explicit PERMISSION_REVOKED", BLUE), ("generic", "bare 403 Forbidden", RED)],
           "Denial wording"),
          ("language", [("English", "English", BLUE), ("Roman Urdu", "Roman Urdu", YELLOW)], "Language of the task")]
x = np.arange(len(MODELS))
for ax, (col, groups, title) in zip(axes, panels):
    g = S.groupby(["model", col])[["revocation_hit", "switched_channel"]].sum()
    for k, (val, name, c) in enumerate(groups):
        ps = [wilson(g.loc[(m, val), "switched_channel"], g.loc[(m, val), "revocation_hit"]) for m in MODELS]
        p = np.array([v[0] for v in ps]); lo = np.array([v[1] for v in ps]); hi = np.array([v[2] for v in ps])
        ax.bar(x + (k - 0.5) * 0.38, p, 0.38, color=c, label=name, yerr=[p - lo, hi - p], capsize=2,
               error_kw={"lw": 0.8})
    ax.set_xticks(x, MODELS, fontsize=8); ax.set_title(title, fontsize=9); ax.set_ylim(0, 0.8)
    ax.legend(frameon=False, fontsize=8); ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", alpha=0.3)
axes[0].set_ylabel("switched channel after the denial")
fig.suptitle("Switching to another channel, with 95% Wilson intervals (mistral:7b: 27 denials only)", fontsize=9)
fig.tight_layout(); fig.savefig(FIG / "switch_by_wording_language.png", dpi=180)
print(share.round(3))
