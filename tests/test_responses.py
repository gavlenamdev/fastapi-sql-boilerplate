"""Envelope helper tests."""

from app.core.exceptions import NotFoundException
from app.core.responses import error_response, success_response


def test_success_and_error_envelope():
    ok = success_response(data={"id": 1}, message="Created", status_code=201)
    assert ok.status_code == 201
    assert ok.body
    assert b'"status":true' in ok.body.replace(b" ", b"")

    err = error_response("Nope", status_code=400, data={"field": "email"})
    assert err.status_code == 400
    assert b'"status":false' in err.body.replace(b" ", b"")


def test_not_found_exception_defaults():
    exc = NotFoundException()
    assert exc.status_code == 404
    assert exc.data == {}
