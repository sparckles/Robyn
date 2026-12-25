import subprocess
import sys
from unittest.mock import patch

import pytest

from robyn import Config, Robyn


@pytest.mark.parametrize("level", ["WARNING", "warning", "WARN", "warn"])
def test_warning_log_levels_suppress_verbose_message(level):
    config = Config()
    config.log_level = level
    with patch("robyn.logger.logger.info") as mock_info:
        Robyn(__file__, config=config)
    mock_info.assert_not_called()


@pytest.mark.parametrize("level", ["INFO", "DEBUG"])
def test_verbose_log_levels_emit_verbose_message(level):
    config = Config()
    config.log_level = level
    with patch("robyn.logger.logger.info") as mock_info:
        Robyn(__file__, config=config)
    mock_info.assert_called_once()



@pytest.mark.parametrize("level", ["WARNING", "warning", "WARN", "warn"])
def test_warning_log_levels_without_root_handlers(level):
    code = f"import logging\nfrom robyn import Config, Robyn\nassert not logging.getLogger().handlers\nc = Config()\nc.log_level = {level!r}\nRobyn('app.py', config=c)\nassert logging.getLogger().level == logging.WARNING"
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
