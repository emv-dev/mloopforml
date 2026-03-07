"""optimize() — decorator factory for mloopforml hyperparameter search.

Usage
-----
::

    import mloopforml as mloop

    @mloop.optimize(
        params={"lr": (0.001, 0.1), "dropout": (0.0, 0.5)},
        max_iterations=50,
        direction="minimize",
        seed=42,
    )
    def train(lr, dropout):
        ...  # return scalar loss

Validation runs at *decoration time* (when ``optimize(...)`` is called), not
at call time — so parameter range errors surface immediately.
"""

import copy
import functools
import math
from collections.abc import Callable
from typing import Any

# ─── Validation helpers ───────────────────────────────────────────────────────


def _validate_params(params: dict[str, Any]) -> None:
    """Validate the params dict at decoration time (API-08)."""
    if not isinstance(params, dict) or len(params) == 0:
        raise ValueError(
            "params must be a non-empty dict mapping parameter names to "
            "(min, max) tuples of finite floats."
        )
    for name, bounds in params.items():
        if not isinstance(bounds, tuple) or len(bounds) != 2:
            raise ValueError(
                f"Each parameter must map to a (min, max) tuple, "
                f"but '{name}' maps to {bounds!r}."
            )
        lo, hi = bounds
        # bool is a subclass of int — exclude it explicitly
        if (
            isinstance(lo, bool)
            or isinstance(hi, bool)
            or not isinstance(lo, (int, float))
            or not isinstance(hi, (int, float))
        ):
            raise ValueError(
                f"Parameter bounds must be numeric (int or float), "
                f"but '{name}' has bounds ({lo!r}, {hi!r})."
            )
        if not math.isfinite(lo) or not math.isfinite(hi):
            raise ValueError(
                f"Parameter bounds must be finite, "
                f"but '{name}' has non-finite bounds ({lo!r}, {hi!r})."
            )
        if lo >= hi:
            raise ValueError(
                f"Parameter bounds must satisfy min < max, "
                f"but '{name}' has lo={lo!r} >= hi={hi!r}."
            )


def _validate_direction(direction: str) -> None:
    """Validate direction string (API-04)."""
    valid = {"minimize", "min", "maximize", "max"}
    if direction not in valid:
        raise ValueError(
            f"direction must be one of {sorted(valid)!r}, got {direction!r}."
        )


def _validate_seed(seed: Any) -> None:
    """Validate seed is int (not bool) or None (API-05)."""
    if seed is not None:
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise ValueError(
                f"seed must be an integer or None, got {seed!r} "
                f"(type {type(seed).__name__!r})."
            )


def _validate_max_iterations(max_iterations: Any) -> None:
    """Validate max_iterations is a positive integer (API-03)."""
    if (
        isinstance(max_iterations, bool)
        or not isinstance(max_iterations, int)
        or max_iterations <= 0
    ):
        raise ValueError(
            f"max_iterations must be a positive integer, got {max_iterations!r}."
        )


def _validate_num_training_runs(num_training_runs: Any) -> None:
    """Validate num_training_runs is a positive integer (OPT-01)."""
    if (
        isinstance(num_training_runs, bool)
        or not isinstance(num_training_runs, int)
        or num_training_runs <= 0
    ):
        raise ValueError(
            f"num_training_runs must be a positive integer, got {num_training_runs!r}."
        )


# ─── Public factory ───────────────────────────────────────────────────────────


def optimize(
    params: dict[str, tuple[float, float]],
    max_iterations: int = 50,
    direction: str = "minimize",
    seed: int | None = None,
    num_training_runs: int = 1,
) -> Callable:
    """Decorator factory that declares a hyperparameter search over *params*.

    Validation runs immediately (at factory-call time), before any function
    is decorated (API-07, API-08).

    Parameters
    ----------
    params:
        Mapping from parameter name to ``(min, max)`` bounds tuple. Both
        bounds must be finite; ``min < max`` required.
    max_iterations:
        Maximum number of optimization iterations. Must be a positive integer.
    direction:
        ``"minimize"`` / ``"min"`` or ``"maximize"`` / ``"max"``.
    seed:
        Integer random seed for reproducibility, or ``None`` for unseeded.
    num_training_runs:
        Number of initial training/bootstrap trials before the optimizer
        takes over. Must be a positive integer. Default is 1.

    Returns
    -------
    Callable
        A decorator that wraps the user's objective function and attaches
        ``._mloop_config``.
    """
    # Deep-copy params BEFORE validation to defend against post-call mutation.
    params = copy.deepcopy(params)

    # ── Staged validation (all at factory-call time) ──────────────────────────
    _validate_params(params)
    _validate_direction(direction)
    _validate_seed(seed)
    _validate_max_iterations(max_iterations)
    _validate_num_training_runs(num_training_runs)

    # ── Compute direction sign ────────────────────────────────────────────────
    direction_sign = -1 if direction in ("minimize", "min") else 1

    # ── Decorator ─────────────────────────────────────────────────────────────
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            raise NotImplementedError(
                "Optimization loop not yet implemented (Phase 4)."
            )

        wrapper._mloop_config = {  # type: ignore[attr-defined]
            "params": params,
            "max_iterations": max_iterations,
            "direction": direction,
            "direction_sign": direction_sign,
            "seed": seed,
            "num_training_runs": num_training_runs,
        }
        return wrapper

    return decorator
