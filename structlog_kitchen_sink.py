#!/usr/bin/env python3
"""A runnable tour of structlog levels and structured logging features."""

import argparse
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

import structlog


LEVELS = {
    "NOTSET": logging.NOTSET,
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}


def add_record_level(_logger, _method_name, event_dict):
    record = event_dict.get("_record")
    if record is not None:
        event_dict["level"] = record.levelname.lower()
    return event_dict


def configure_logging(level: int, log_file: Path | None = None) -> None:
    logging.disable(logging.NOTSET - 1)
    logging.getLogger().setLevel(logging.NOTSET)

    logger = logging.getLogger("structlog_kitchen_sink")
    logger.setLevel(level)
    logger.propagate = False

    formatter = structlog.stdlib.ProcessorFormatter(
        processors=[
            add_record_level,
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            structlog.processors.JSONRenderer(),
        ],
        foreign_pre_chain=[
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", key="timestamp"),
            structlog.stdlib.ExtraAdder(),
        ],
    )

    console = logging.StreamHandler()
    console.setFormatter(formatter)
    logger.addHandler(console)

    if log_file is not None:
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=1_000_000,
            backupCount=3,
            encoding="utf-8",
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", key="timestamp"),
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--level",
        choices=LEVELS,
        default="NOTSET",
        help="minimum logger level (default: NOTSET, so every example is shown)",
    )
    parser.add_argument(
        "--log-file",
        type=Path,
        help="also write JSON lines to this rotating log file",
    )
    args = parser.parse_args()

    configure_logging(LEVELS[args.level], args.log_file)
    log = structlog.get_logger("structlog_kitchen_sink").bind(request_id="demo-001")

    logging.getLogger("structlog_kitchen_sink").log(
        logging.NOTSET,
        "NOTSET: no severity specified",
        extra={"request_id": "demo-001"},
    )
    log.debug("DEBUG: diagnostic details for developers", component="demo")
    log.info("INFO: normal application event", user_id=42)
    log.warning("WARNING: something unexpected, but recoverable")
    log.error("ERROR: an operation failed", operation="save")
    log.critical("CRITICAL: the application may not be able to continue")

    try:
        int("not a number")
    except ValueError:
        log.exception("Exception traceback included automatically")

    log.info("Stack trace included", stack_info=True)
    log.info("Context is bound to every event")


if __name__ == "__main__":
    main()
