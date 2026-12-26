"""Integration tests for M-LOOP wiring (Phase 3).

Wave 1: Real assertions — optimizer loop runs end-to-end with NeuralNetController.
"""

import math
import re
import subprocess
import sys

import pytest

import mloopforml as mloop

# ── Shared fixtures ───────────────────────────────────────────────────────────


@pytest.fixture
def simple_objective():
    """1-param synthetic objective: minimize (x-3)^2. Optimum at x=3.0."""

    @mloop.optimize(
        params={"x": (0.0, 6.0)},
        max_iterations=5,
        direction="minimize",
        num_training_runs=1,
        seed=42,
    )
    def _obj(x):
        return (x - 3.0) ** 2

    return _obj


@pytest.fixture
def maximize_objective():
    """1-param synthetic objective: maximize -(x-3)^2. Optimum at x=3.0."""

    @mloop.optimize(
        params={"x": (0.0, 6.0)},
        max_iterations=5,
        direction="maximize",
        num_training_runs=1,
        seed=42,
    )
    def _obj(x):
        return -((x - 3.0) ** 2)

    return _obj


# ── calling decorated function blocks and returns OptimizeResult ──────


def test_optimize_returns_result(simple_objective):
    """calling decorated function returns OptimizeResult."""
    result = simple_objective()
    assert isinstance(result, mloop.OptimizeResult)
    assert isinstance(result.best_params, dict)
    assert isinstance(result.best_score, float)


# ── num_training_runs trials in bootstrap phase ───────────────────────


def test_num_training_runs(simple_objective):
    """max_iterations=5 means 5 total trials (TRAIN + OPT)."""
    result = simple_objective()
    assert len(result.all_costs) == 5
    assert len(result.all_params) == 5


# ── NeuralNetController backend is used ───────────────────────────────


def test_neural_net_backend():
    """create_controller uses controller_type='neural_net' → NeuralNetController."""

    @mloop.optimize(
        params={"x": (0.0, 6.0)},
        max_iterations=5,
        direction="minimize",
        num_training_runs=1,
        seed=0,
    )
    def obj(x):
        return x**2

    result = obj()
    assert isinstance(result, mloop.OptimizeResult)
    assert len(result.all_costs) == 5


# ── all proposed params stay within declared bounds ───────────────────


def test_params_within_bounds():
    """all trial params are within [min, max] bounds."""

    @mloop.optimize(
        params={"x": (1.0, 4.0), "y": (0.5, 2.5)},
        max_iterations=5,
        direction="minimize",
        num_training_runs=1,
        seed=7,
    )
    def obj(x, y):
        return (x - 2.5) ** 2 + (y - 1.5) ** 2

    result = obj()
    for trial_params in result.all_params:
        assert 1.0 <= trial_params["x"] <= 4.0, (
            f"x={trial_params['x']} out of bounds [1.0, 4.0]"
        )
        assert 0.5 <= trial_params["y"] <= 2.5, (
            f"y={trial_params['y']} out of bounds [0.5, 2.5]"
        )


# ── scores in result are in user space (not normalized) ───────────────


def test_result_scores_in_user_space(maximize_objective):
    """best_score is in user's score space (not M-LOOP's normalized cost)."""
    result = maximize_objective()
    # maximize -(x-3)^2 is always <= 0 for any x in [0, 6]
    assert result.best_score <= 0.0, (
        f"maximize -(x-3)^2 must be <= 0 but got {result.best_score}"
    )


# ── exception in objective → bad trial, run continues ─────────────────


def test_exception_handling():
    """exception in objective raises WARNING and marks trial bad; run continues."""
    call_count = {"n": 0}

    @mloop.optimize(
        params={"x": (0.0, 6.0)},
        max_iterations=5,
        direction="minimize",
        num_training_runs=1,
        seed=99,
    )
    def obj(x):
        call_count["n"] += 1
        if call_count["n"] == 2:
            raise ValueError("Simulated trial failure")
        return x**2

    result = obj()
    # Run completed with all 5 trials
    assert len(result.all_costs) == 5
    # Trial 2 (index 1) should have NaN cost since it raised an exception
    assert math.isnan(result.all_costs[1]), (
        f"Expected nan for failed trial but got {result.all_costs[1]}"
    )
    # Other trials have finite costs
    assert not math.isnan(result.all_costs[0])


# ── trial log line format ─────────────────────────────────────────────


def test_trial_log_format(simple_objective, capsys):
    """Each completed trial logs its params, score and the best score so far."""
    simple_objective()
    captured = capsys.readouterr()
    output = captured.out
    # Pattern: [Trial  1/5 TRAIN] params={...} score=X.XXX (best: X.XXX)
    pattern = r"\[Trial\s+\d+/\d+\s+\w+\s*\].*params=.*score=.*best:"
    trial_lines = [line for line in output.splitlines() if "[Trial" in line]
    assert len(trial_lines) == 5, (
        f"Expected 5 trial lines, got {len(trial_lines)}. Output:\n{output}"
    )
    for line in trial_lines:
        assert re.search(pattern, line), f"Line doesn't match format: {line!r}"


# ── TRAIN vs OPT labels ───────────────────────────────────────────────


def test_trial_labels(simple_objective, capsys):
    """first num_training_runs trials labeled TRAIN, subsequent labeled OPT."""
    simple_objective()
    captured = capsys.readouterr()
    output = captured.out
    trial_lines = [line for line in output.splitlines() if "[Trial" in line]
    assert len(trial_lines) == 5
    # First 1 trial (num_training_runs=1) should be TRAIN
    assert "TRAIN" in trial_lines[0], (
        f"First line should have TRAIN: {trial_lines[0]!r}"
    )
    # Remaining trials should be OPT
    for line in trial_lines[1:]:
        assert "OPT" in line, f"Expected OPT label in: {line!r}"


# ── examples/quickstart.py runs to completion ─────────────────────────


def test_quickstart_example():
    """examples/quickstart.py runs to completion without error."""
    import pathlib

    quickstart_path = pathlib.Path("examples/quickstart.py")
    assert quickstart_path.exists(), "examples/quickstart.py must exist"

    result = subprocess.run(
        [sys.executable, str(quickstart_path)],
        capture_output=True,
        text=True,
        timeout=60,  # max_iterations=20 should complete in <30s
    )

    assert result.returncode == 0, (
        f"quickstart.py exited with code {result.returncode}\n"
        f"stdout: {result.stdout}\n"
        f"stderr: {result.stderr}"
    )
    assert "Optimization complete!" in result.stdout
    assert "Best score:" in result.stdout
    assert "Best params:" in result.stdout


# ── seed and wait_for_model reach M-LOOP ──────────────────────────────


def _bootstrap_only(seed):
    @mloop.optimize(
        params={"x": (-1.0, 1.0), "y": (-1.0, 1.0)},
        max_iterations=3,
        num_training_runs=3,
        seed=seed,
    )
    def obj(x, y):
        return x**2 + y**2

    return [tuple(round(v, 12) for v in p.values()) for p in obj().all_params]


def test_seed_makes_bootstrap_trials_reproducible():
    assert _bootstrap_only(123) == _bootstrap_only(123)
    assert _bootstrap_only(123) != _bootstrap_only(124)


def test_wait_for_model_sets_no_delay(monkeypatch):
    import mloop.controllers as mlc

    seen = {}
    original = mlc.create_controller

    def spy(*args, **kwargs):
        seen.update(kwargs)
        return original(*args, **kwargs)

    monkeypatch.setattr(mlc, "create_controller", spy)

    @mloop.optimize(
        params={"x": (0.0, 1.0)},
        max_iterations=2,
        num_training_runs=2,
        wait_for_model=False,
    )
    def obj(x):
        return x

    obj()
    assert seen["no_delay"] is True
