import os
import sys

from robyn.argument_parser import Config


def test_fast_mode_uses_process_cpu_count(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["app.py", "--fast"])
    monkeypatch.setattr(os, "process_cpu_count", lambda: 4, raising=False)
    monkeypatch.setattr(os, "cpu_count", lambda: 64)
    config = Config()
    assert (config.processes, config.workers, config.log_level) == (4, 1, "WARNING")


def test_fast_mode_uses_affinity_on_older_python(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["app.py", "--fast"])
    monkeypatch.delattr(os, "process_cpu_count", raising=False)
    monkeypatch.setattr(os, "sched_getaffinity", lambda pid: {0, 2}, raising=False)
    monkeypatch.setattr(os, "cpu_count", lambda: 64)
    config = Config()
    assert (config.processes, config.workers) == (2, 1)


def test_fast_mode_falls_back_when_affinity_unavailable(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["app.py", "--fast"])
    monkeypatch.delattr(os, "process_cpu_count", raising=False)

    def affinity_unavailable(pid):
        raise OSError("affinity unavailable")

    monkeypatch.setattr(os, "sched_getaffinity", affinity_unavailable, raising=False)
    monkeypatch.setattr(os, "cpu_count", lambda: None)
    config = Config()
    assert (config.processes, config.workers) == (1, 1)


def test_fast_mode_preserves_explicit_overrides(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["app.py", "--fast", "--processes", "3", "--workers", "2", "--log-level", "INFO"])
    config = Config()
    assert (config.processes, config.workers, config.log_level) == (3, 2, "INFO")


def test_default_config_remains_single_process(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["app.py"])
    config = Config()
    assert (config.processes, config.workers, config.log_level) == (1, 1, "INFO")
