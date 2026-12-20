import pytest

from integration_tests.helpers.http_methods_helpers import post


@pytest.mark.benchmark
@pytest.mark.parametrize("function_type", ["sync", "async"])
def test_post(function_type: str, session):
    res = post(f"/{function_type}/dict")
    assert res.text == f"{function_type} dict post"
    assert function_type in res.headers
    assert res.headers[function_type] == "dict"


@pytest.mark.benchmark
@pytest.mark.parametrize("function_type", ["sync", "async"])
def test_post_with_param(function_type: str, session):
    res = post(f"/{function_type}/body", data={"hello": "world"})
    assert res.text == "hello=world"


@pytest.mark.parametrize("function_type", ["sync", "async"])
def test_post_chunked_binary_body(function_type: str, session):
    chunks = (b"hello\x00", b"\xff\xfe", bytes(range(256)) * 64)
    res = post(
        f"/{function_type}/body",
        data=iter(chunks),
        headers={"Content-Type": "application/octet-stream"},
    )
    assert res.content == b"".join(chunks)
