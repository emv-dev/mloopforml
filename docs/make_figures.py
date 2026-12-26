"""Regenerate the README figure: ``python docs/make_figures.py`` (needs matplotlib).

Tunes two hyperparameters of a synthetic validation-loss surface with mloopforml and
compares it with random search on the same budget.
"""

import logging
import random
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import mloopforml as mloop  # noqa: E402

logging.getLogger("mloop").setLevel(logging.ERROR)

DOCS = Path(__file__).parent
BOUNDS = {"log_lr": (-5.0, -1.0), "dropout": (0.0, 0.6)}
BEST_LOSS = 0.25  # at log_lr = -2.5, dropout = 0.2
TRIALS, TRAINING_RUNS, SEEDS = 40, 8, (1, 2, 3)
RED, GREY = "#d1495b", "#8a8f98"


def validation_loss(log_lr, dropout):
    """A smooth stand-in for a model's validation loss."""
    return BEST_LOSS + 0.3 * (log_lr + 2.5) ** 2 + 4 * (dropout - 0.2) ** 2


def tune(seed):
    @mloop.optimize(
        params=BOUNDS, max_iterations=TRIALS, num_training_runs=TRAINING_RUNS, seed=seed
    )
    def objective(log_lr, dropout):
        return validation_loss(log_lr, dropout)

    return objective()


def random_search(seed):
    rng = random.Random(seed)
    losses = [
        validation_loss(*(rng.uniform(*b) for b in BOUNDS.values()))
        for _ in range(TRIALS)
    ]
    return np.minimum.accumulate(losses) - BEST_LOSS


def main() -> None:
    runs = [tune(seed) for seed in SEEDS]
    regrets = np.array([np.minimum.accumulate(r.all_costs) - BEST_LOSS for r in runs])
    baseline = np.array([random_search(seed) for seed in range(500)])
    trials = np.arange(1, TRIALS + 1)

    fig, (left, right) = plt.subplots(
        1, 2, figsize=(9.4, 3.8), gridspec_kw={"width_ratios": [1.15, 1]}
    )
    low, mid, high = np.percentile(baseline, [25, 50, 75], axis=0)
    left.fill_between(trials, low, high, color=GREY, alpha=0.25, lw=0)
    left.semilogy(trials, mid, color=GREY, lw=2, label="random search (median of 500)")
    for i, regret in enumerate(regrets):
        label = f"mloopforml ({len(SEEDS)} seeds)" if i == 0 else None
        left.semilogy(trials, regret, color=RED, lw=1.6, alpha=0.85, label=label)
    left.axvspan(0.5, TRAINING_RUNS + 0.5, color=GREY, alpha=0.12, lw=0)
    left.text(TRAINING_RUNS / 2 + 0.5, 1.2, "random\nstart", ha="center", fontsize=9)
    left.set_xlabel("trial")
    left.set_ylabel("best loss so far − optimum")
    left.legend(frameon=False, fontsize=9, loc="lower left")
    left.spines[["top", "right"]].set_visible(False)

    run = runs[0]
    xs = np.array([p["log_lr"] for p in run.all_params])
    ys = np.array([p["dropout"] for p in run.all_params])
    gx, gy = np.meshgrid(
        np.linspace(*BOUNDS["log_lr"], 200), np.linspace(*BOUNDS["dropout"], 200)
    )
    right.contourf(
        gx, gy, np.log10(validation_loss(gx, gy) - BEST_LOSS + 1e-3), 25, cmap="Blues_r"
    )
    points = right.scatter(
        xs,
        ys,
        c=np.arange(1, len(xs) + 1),
        cmap="autumn",
        s=24,
        edgecolor="k",
        lw=0.4,
        zorder=3,
    )
    right.plot(-2.5, 0.2, "w*", ms=14, mec="k", zorder=4, label="optimum")
    right.set_xlabel(r"$\log_{10}$ learning rate")
    right.set_ylabel("dropout")
    right.legend(fontsize=8, loc="upper right")
    fig.colorbar(points, ax=right, label="trial", fraction=0.05)
    fig.suptitle(
        "Tuning two hyperparameters of a synthetic validation loss", fontsize=11
    )
    fig.tight_layout()
    fig.savefig(DOCS / "tuning.png", dpi=170)
    print(
        "final regret per seed:",
        [f"{r[-1]:.2g}" for r in regrets],
        "random median:",
        f"{mid[-1]:.2g}",
    )


if __name__ == "__main__":
    main()
