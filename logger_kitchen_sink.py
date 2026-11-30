#!/usr/bin/env python3
"""A runnable tour of Python's standard logging levels and common features."""

import argparse
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


LEVELS = {
    "NOTSET": logging.NOTSET,
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}


def make_logger(level: int, log_file: Path | None = None) -> logging.Logger:
    logging.disable(logging.NOTSET - 1)
    logging.getLogger().setLevel(logging.NOTSET)
    logger = logging.getLogger("kitchen_sink")
    logger.setLevel(level)
    logger.propagate = False

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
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

    return logger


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
        help="also write to this rotating log file",
    )
    args = parser.parse_args()

    logger = make_logger(LEVELS[args.level], args.log_file)
    log = logging.LoggerAdapter(logger, {"request_id": "demo-001"})

    log.log(logging.NOTSET, "NOTSET: no severity specified")
    log.debug("DEBUG: diagnostic details for developers")
    log.info("INFO: normal application event")
    log.warning("WARNING: something unexpected, but recoverable")
    log.error("ERROR: an operation failed")
    log.critical("CRITICAL: the application may not be able to continue")

    try:
        int("not a number")
    except ValueError:
        log.exception("Exception traceback included automatically")

    log.info("Stack trace included", stack_info=True)
    log.info("Context is available on the adapter: %s", log.extra["request_id"])


if __name__ == "__main__":
    main()
