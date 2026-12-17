import os
import pathlib

import pytest

from robyn.env_populator import load_vars, parser


@pytest.fixture
def env_file():
    CONTENT = """ROBYN_PORT=8080
ROBYN_HOST=127.0.0.1"""
    path = pathlib.Path(__file__).parent
    env_path = path / "robyn.env"
    env_path.write_text(CONTENT)
    yield
    env_path.unlink()
    # Clean up environment variables if they exist
    if "ROBYN_PORT" in os.environ:
        del os.environ["ROBYN_PORT"]
    if "ROBYN_HOST" in os.environ:
        del os.environ["ROBYN_HOST"]


# this tests if a connection can be made to the server with the correct port imported from the env file
@pytest.mark.benchmark
def test_env_population(env_file):
    # Clean up environment variables before test to ensure fresh state
    if "ROBYN_PORT" in os.environ:
        del os.environ["ROBYN_PORT"]
    if "ROBYN_HOST" in os.environ:
        del os.environ["ROBYN_HOST"]

    path = pathlib.Path(__file__).parent
    env_path = path / "robyn.env"
    load_vars(variables=parser(config_path=env_path))
    PORT = os.environ["ROBYN_PORT"]
    HOST = os.environ["ROBYN_HOST"]
    assert PORT == "8080"
    assert HOST == "127.0.0.1"


@pytest.mark.parametrize(
    "value,expected",
    [("True", True), ("true", True), ("TRUE", True), ("False", False), ("false", False), ("", False)],
)
def test_get_bool_env(monkeypatch, value, expected):
    from robyn.env_populator import get_bool_env

    monkeypatch.setenv("ROBYN_BROWSER_OPEN", value)
    assert get_bool_env("ROBYN_BROWSER_OPEN", False) is expected
    assert get_bool_env("ROBYN_BROWSER_OPEN", True) is expected


def test_get_bool_env_unset_uses_default(monkeypatch):
    from robyn.env_populator import get_bool_env

    monkeypatch.delenv("ROBYN_BROWSER_OPEN", raising=False)
    assert get_bool_env("ROBYN_BROWSER_OPEN", False) is False
    assert get_bool_env("ROBYN_BROWSER_OPEN", True) is True
