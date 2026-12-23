"""Route-scoped before/after_request hooks must run for every HTTP method and honour SubRouter prefixes."""

import pytest

from robyn import Request, Response, Robyn, SubRouter
from robyn.authentication import AuthenticationHandler, BearerGetter
from robyn.testing import TestClient

METHODS = ["get", "post", "put", "patch", "delete"]


def _deny(request: Request):
    return Response(status_code=401, headers={}, description="unauthorized")


def _add_routes(router, path: str):
    for method in METHODS:

        def handler():
            return "reached"

        getattr(router, method)(path)(handler)


@pytest.mark.parametrize("method", METHODS)
def test_before_request_guard_runs_for_every_method(method):
    app = Robyn(__file__)
    app.before_request("/admin/:id")(_deny)
    _add_routes(app, "/admin/:id")
    _add_routes(app, "/open")

    with TestClient(app) as client:
        assert getattr(client, method)("/admin/1").status_code == 401
        assert getattr(client, method)("/open").status_code == 200


@pytest.mark.parametrize("method", METHODS)
def test_subrouter_before_request_uses_prefix(method):
    app = Robyn(__file__)
    billing = SubRouter(prefix="/billing")
    billing.before_request("/refund")(_deny)
    _add_routes(billing, "/refund")
    app.include_router(billing)
    _add_routes(app, "/refund")

    with TestClient(app) as client:
        assert getattr(client, method)("/billing/refund").status_code == 401
        assert getattr(client, method)("/refund").status_code == 200


def test_nested_subrouter_middleware_prefix_accumulates():
    app = Robyn(__file__)
    v1 = SubRouter(prefix="/v1")
    users = SubRouter(prefix="/users")
    users.before_request("/me")(_deny)
    users.after_request("/me")(lambda response: response)
    v1.include_router(users)
    app.include_router(v1)

    assert {mw.route for mw in app.middleware_router.get_route_middlewares()} == {"/v1/users/me"}


@pytest.mark.parametrize("args", [(), (None,), ("",)])
def test_subrouter_global_middleware_stays_global(args):
    app = Robyn(__file__)
    sub = SubRouter(prefix="/sub")
    sub.before_request(*args)(_deny)
    app.include_router(sub)

    assert len(app.middleware_router.get_global_middlewares()) == 1
    assert app.middleware_router.get_route_middlewares() == []


def test_subrouter_after_request_empty_endpoint_stays_global():
    app = Robyn(__file__)
    sub = SubRouter(prefix="/sub")
    sub.after_request("")(lambda response: response)
    app.include_router(sub)

    assert len(app.middleware_router.get_global_middlewares()) == 1
    assert app.middleware_router.get_route_middlewares() == []


@pytest.mark.parametrize("method", METHODS)
def test_route_hook_does_not_shadow_authentication(method):
    class RejectAll(AuthenticationHandler):
        def authenticate(self, request: Request):
            return None

    app = Robyn(__file__)
    app.configure_authentication(RejectAll(token_getter=BearerGetter()))
    app.before_request("/x")(lambda request: request)
    getattr(app, method)("/x", auth_required=True)(lambda: "reached")

    with TestClient(app) as client:
        assert getattr(client, method)("/x").status_code == 401


def test_test_client_runs_after_request_chain_in_order():
    calls = []
    app = Robyn(__file__)
    app.after_request("/x")(lambda response: calls.append("first") or response)
    app.after_request("/x")(lambda response: calls.append("second") or response)
    app.get("/x")(lambda: Response(status_code=200, headers={}, description="ok"))

    with TestClient(app) as client:
        assert client.get("/x").status_code == 200
    assert calls == ["first", "second"]
