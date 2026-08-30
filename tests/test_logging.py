"""Logging setup tests."""

import json
import logging

from app.core.config import Settings
from app.core.logging import JsonFormatter, RequestIdFilter, setup_logging
from app.middlewares.request_id import request_id_ctx


def test_json_formatter_includes_request_id():
    token = request_id_ctx.set("abc-123")
    try:
        record = logging.LogRecord("app", logging.INFO, __file__, 1, "hello", (), None)
        record.method = "GET"
        record.path = "/health"
        record.status = 200
        record.duration_ms = 1.2
        payload = json.loads(JsonFormatter().format(record))
        assert payload["message"] == "hello"
        assert payload["request_id"] == "abc-123"
        assert payload["method"] == "GET"
    finally:
        request_id_ctx.reset(token)


def test_request_id_filter_and_setup():
    record = logging.LogRecord("app", logging.INFO, __file__, 1, "x", (), None)
    assert RequestIdFilter().filter(record) is True
    setup_logging(Settings(log_json=True, log_level="INFO"))
    setup_logging(Settings(log_json=False, log_level="DEBUG"))
    assert logging.getLogger().handlers
