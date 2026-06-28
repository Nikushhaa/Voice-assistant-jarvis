"""
logger.py — Centralised logging setup
======================================
Call `get_logger(__name__)` in every module.
"""

from __future__ import annotations
import logging
import logging.handlers
import sys
from pathlib import Path

from jarvis.config import LOG_FILE, LOG_LEVEL, LOG_MAX_BYTES, LOG_BACKUP_COUNT

_LOG_FMT  = "%(asctime)s [%(levelname)-8s] %(name)s — %(message)s"
_DATE_FMT = "%Y-%m-%d %H:%M:%S"
_initialised = False


def _setup() -> None:
    global _initialised
    if _initialised:
        return

    root = logging.getLogger()
    root.setLevel(getattr(logging, LOG_LEVEL, logging.INFO))

    # Console handler — coloured levels
    ch = logging.StreamHandler(sys.stdout)
    ch.setFormatter(_ColouredFormatter(_LOG_FMT, _DATE_FMT))
    root.addHandler(ch)

    # Rotating file handler
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    fh = logging.handlers.RotatingFileHandler(
        LOG_FILE, maxBytes=LOG_MAX_BYTES,
        backupCount=LOG_BACKUP_COUNT, encoding="utf-8"
    )
    fh.setFormatter(logging.Formatter(_LOG_FMT, _DATE_FMT))
    root.addHandler(fh)

    _initialised = True


class _ColouredFormatter(logging.Formatter):
    _COLOURS = {
        "DEBUG":    "\033[36m",   # cyan
        "INFO":     "\033[32m",   # green
        "WARNING":  "\033[33m",   # yellow
        "ERROR":    "\033[31m",   # red
        "CRITICAL": "\033[35m",   # magenta
    }
    _RESET = "\033[0m"

    def format(self, record: logging.LogRecord) -> str:
        colour = self._COLOURS.get(record.levelname, "")
        record.levelname = f"{colour}{record.levelname}{self._RESET}"
        return super().format(record)


def get_logger(name: str) -> logging.Logger:
    _setup()
    return logging.getLogger(name)