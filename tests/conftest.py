"""Shared pytest fixtures for mloopforml test suite."""

import logging
import pytest


@pytest.fixture(autouse=True, scope="session")
def suppress_mloop_logging():
    """Suppress M-LOOP's verbose logger for the entire test session.

    M-LOOP's _config_logger adds handlers and writes to M-LOOP_logs/.
    Setting ERROR level before any M-LOOP import prevents file creation
    and keeps test output clean.
    """
    logging.getLogger("mloop").setLevel(logging.ERROR)
