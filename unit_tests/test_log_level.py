import os
import subprocess
import sys
from unittest.mock import patch

import pytest

from robyn import Config, Robyn
from robyn.logger import logger as robyn_logger


@pytest.mark.parametrize("level", ["WARNING", "warning", "WARN", "warn"])
def test_warning_log_levels_suppress_verbose_message(level):
    config = Config()
    config.log_level = level
    with patch.object(robyn_logger, "info") as mock_info:
        Robyn(__file__, config=config)
    mock_info.assert_not_called()


@pytest.mark.parametrize("level", ["INFO", "DEBUG"])
def test_verbose_log_levels_emit_verbose_message(level):
    config = Config()
    config.log_level = level
    with patch.object(robyn_logger, "info") as mock_info:
        Robyn(__file__, config=config)
    mock_info.assert_called_once()


@pytest.mark.parametrize("level", ["WARNING", "warning", "WARN", "warn"])
def test_warning_log_levels_without_root_handlers(level, tmp_path):
    app_path = str(tmp_path / "app.py")
    env = os.environ.copy()
    env.pop("ROBYN_DEV_MODE", None)
    code = (
        f"import logging\n"
        f"from robyn import Config, Robyn\n"
        f"assert not logging.getLogger().handlers\n"
        f"c = Config()\n"
        f"c.log_level = {level!r}\n"
        f"Robyn({app_path!r}, config=c)\n"
        f"assert logging.getLogger().level == logging.WARNING"
    )
    r = subprocess.run([sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
