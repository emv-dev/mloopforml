"""Integration tests for M-LOOP wiring (Phase 3).

Wave 0: All tests are stubs that expect NotImplementedError until Wave 1
implements the optimization loop. In Wave 1, remove the pytest.raises
wrappers and add real assertions.
"""

import logging
import math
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


# ── API-06: calling decorated function blocks and returns OptimizeResult ──────


def test_optimize_returns_result(simple_objective):
    """API-06: calling decorated function returns OptimizeResult."""
    # TODO Wave 1: remove raises, add real assertions
    with pytest.raises(NotImplementedError):
        result = simple_objective()


# ── OPT-01: num_training_runs trials in bootstrap phase ───────────────────────


def test_num_training_runs(simple_objective):
    """OPT-01: num_training_runs=1 means 1 TRAIN-phase trial before OPT phase."""
    # TODO Wave 1: verify len(result.all_costs) == max_iterations
    with pytest.raises(NotImplementedError):
        result = simple_objective()


# ── OPT-02: NeuralNetController backend is used ───────────────────────────────


def test_neural_net_backend():
    """OPT-02: create_controller uses controller_type='neural_net'."""

    @mloop.optimize(
        params={"x": (0.0, 6.0)},
        max_iterations=5,
        direction="minimize",
        num_training_runs=1,
        seed=0,
    )
    def obj(x):
        return x**2

    # TODO Wave 1: verify controller type via mloop.controllers module
    with pytest.raises(NotImplementedError):
        obj()


# ── OPT-03: all proposed params stay within declared bounds ───────────────────


def test_params_within_bounds():
    """OPT-03: all trial params are within [min, max] bounds."""

    @mloop.optimize(
        params={"x": (1.0, 4.0), "y": (0.5, 2.5)},
        max_iterations=5,
        direction="minimize",
        num_training_runs=1,
        seed=7,
    )
    def obj(x, y):
        return (x - 2.5) ** 2 + (y - 1.5) ** 2

    # TODO Wave 1: assert all params in result.all_params are within bounds
    with pytest.raises(NotImplementedError):
        obj()


# ── OPT-05: scores in result are in user space (not normalized) ───────────────


def test_result_scores_in_user_space(maximize_objective):
    """OPT-05: best_score is in user's score space (not M-LOOP's normalized cost)."""
    # TODO Wave 1: assert result.best_score <= 0 (maximize -(x-3)^2 is always <=0)
    with pytest.raises(NotImplementedError):
        result = maximize_objective()


# ── OPT-06: exception in objective → bad trial, run continues ─────────────────


def test_exception_handling():
    """OPT-06: exception in objective raises WARNING and marks trial bad; run continues."""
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

    # TODO Wave 1: assert run completes, result has nan in all_costs for trial 2
    with pytest.raises(NotImplementedError):
        obj()


# ── OBS-01: trial log line format ─────────────────────────────────────────────


def test_trial_log_format(simple_objective, capsys):
    """OBS-01: each completed trial emits '[Trial N/M LABEL] params={...} score=X.XXX (best: X.XXX)'."""
    # TODO Wave 1: capture stdout, verify format with regex
    with pytest.raises(NotImplementedError):
        simple_objective()


# ── OBS-02: TRAIN vs OPT labels ───────────────────────────────────────────────


def test_trial_labels(simple_objective, capsys):
    """OBS-02: first num_training_runs trials labeled TRAIN, subsequent labeled OPT."""
    # TODO Wave 1: capture stdout, verify first line has 'TRAIN', rest have 'OPT'
    with pytest.raises(NotImplementedError):
        simple_objective()


# ── EX-01: examples/quickstart.py runs to completion ─────────────────────────


def test_quickstart_example():
    """EX-01: examples/quickstart.py is importable and runnable as __main__."""
    import importlib.util
    import pathlib

    path = pathlib.Path("examples/quickstart.py")
    assert path.exists(), "examples/quickstart.py must exist"

    spec = importlib.util.spec_from_file_location("quickstart", path)
    mod = importlib.util.module_from_spec(spec)
    # TODO Wave 1: actually exec the module (requires working optimizer)
    # For now, just verify it's importable (spec creation succeeds)
    assert spec is not None
