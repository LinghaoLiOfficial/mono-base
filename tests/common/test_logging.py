import logging
from io import StringIO

import pytest
from loguru import logger

from monobase.common import LoggingConfig, configure_logging


def teardown_function():
    logger.remove()


def test_configure_logging_writes_to_console_sink():
    stream = StringIO()

    configure_logging(
        LoggingConfig(
            level="INFO",
            console_sink=stream,
            colorize_console=False,
            console_format="{level}:{message}",
            intercept_loggers=(),
        )
    )
    logger.info("hello logger")

    output = stream.getvalue()
    assert "INFO:Logger started" in output
    assert "INFO:hello logger" in output


def test_configure_logging_intercepts_standard_logging():
    stream = StringIO()

    configure_logging(
        LoggingConfig(
            level="INFO",
            console_sink=stream,
            colorize_console=False,
            console_format="{level}:{message}",
            intercept_loggers=("example",),
        )
    )
    logging.getLogger("example").warning("standard warning")

    assert "WARNING:standard warning" in stream.getvalue()


def test_configure_logging_writes_file_and_error_file(tmp_path):
    log_file = tmp_path / "app.log"

    configure_logging(
        LoggingConfig(
            level="INFO",
            log_to_console=False,
            log_to_file=True,
            file_path=log_file,
            enqueue_file=False,
            compression=None,
            file_format="{level}:{message}",
            intercept_loggers=(),
        )
    )
    logger.info("ordinary event")
    logger.warning("recoverable issue")

    assert "INFO:ordinary event" in log_file.read_text(encoding="utf-8")
    assert "WARNING:recoverable issue" in log_file.read_text(encoding="utf-8")
    assert "WARNING:recoverable issue" in log_file.with_suffix(".error.log").read_text(encoding="utf-8")


def test_logging_config_validates_file_path():
    with pytest.raises(ValueError, match="file_path is required"):
        LoggingConfig(log_to_file=True)
