import logging
import re
import sys

SENSITIVE_PATTERNS = [
    re.compile(r"(Bearer\s+)[A-Za-z0-9\-._~+/]+=*", re.IGNORECASE),
    re.compile(r"(sk-[A-Za-z0-9\-_]{16,})"),
    re.compile(r"(gsk_[A-Za-z0-9\-_]{16,})"),
    re.compile(r"(AIza[0-9A-Za-z\-_]{20,})"),
    re.compile(r"(AQ\.[0-9A-Za-z\-_]{20,})"),
]


class RedactingFormatter(logging.Formatter):
    """Ensures API keys, bearer tokens, and raw credentials never leak into logs."""

    def format(self, record: logging.LogRecord) -> str:
        rendered = super().format(record)
        for pattern in SENSITIVE_PATTERNS:
            rendered = pattern.sub("[REDACTED]", rendered)
        return rendered


def configure_logging() -> logging.Logger:
    logger = logging.getLogger("talentlens")
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler(sys.stdout)
    formatter = RedactingFormatter(
        fmt="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%SZ",
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.propagate = False
    return logger


logger = configure_logging()
