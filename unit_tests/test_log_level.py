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
