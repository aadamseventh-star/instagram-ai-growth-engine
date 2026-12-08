"""Imports every module that registers a job type, so workers and the tick know all handlers."""

from __future__ import annotations

import research_engine.jobs  # noqa: F401 - registers research.run
