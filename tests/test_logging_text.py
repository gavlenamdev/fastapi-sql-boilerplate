"""Text formatter coverage."""

import logging
import sys

from app.core.logging import TextFormatter


def test_text_formatter_with_and_without_exception():
    formatter = TextFormatter()
    record = logging.LogRecord("app", logging.INFO, __file__, 1, "plain", (), None)
    assert "plain" in formatter.format(record)

    try:
        raise ValueError("boom")
    except ValueError:
        err_record = logging.LogRecord(
            "app",
            logging.ERROR,
            __file__,
            1,
            "failed",
            (),
            sys.exc_info(),
        )
        formatted = formatter.format(err_record)
        assert "failed" in formatted
        assert "ValueError" in formatted
