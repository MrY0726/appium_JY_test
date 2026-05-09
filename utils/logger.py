from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import sys
from loguru import logger


@dataclass(frozen=True)
class LogPaths:
    latest_log: Path
    history_log: Path


_LOGGER_READY = False
_LOG_PATHS: LogPaths | None = None


def setup_logger() -> LogPaths:
    global _LOGGER_READY, _LOG_PATHS

    if _LOGGER_READY and _LOG_PATHS is not None:
        return _LOG_PATHS

    project_root = Path(__file__).resolve().parents[1]
    logs_dir = project_root / "artifacts" / "logs"
    history_dir = logs_dir / "history"
    logs_dir.mkdir(parents=True, exist_ok=True)
    history_dir.mkdir(parents=True, exist_ok=True)

    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    latest_log = logs_dir / "latest.log"
    history_log = history_dir / f"run_{run_id}.log"

    console_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
        "<level>{message}</level>"
    )
    file_format = (
        "{time:YYYY-MM-DD HH:mm:ss} | "
        "{level} | "
        "{name}:{function}:{line} - "
        "{message}"
    )

    logger.remove()
    logger.add(
        sys.stdout,
        level="INFO",
        colorize=True,
        format=console_format,
    )
    logger.add(
        latest_log,
        level="INFO",
        encoding="utf-8",
        mode="w",
        enqueue=True,
        format=file_format,
    )
    logger.add(
        history_log,
        level="INFO",
        encoding="utf-8",
        mode="w",
        enqueue=True,
        format=file_format,
    )

    _LOG_PATHS = LogPaths(latest_log=latest_log, history_log=history_log)
    _LOGGER_READY = True
    logger.info("日志初始化完成，latest={}, history={}", latest_log, history_log)
    return _LOG_PATHS


def get_logger():
    setup_logger()
    return logger


def get_log_paths() -> LogPaths:
    paths = setup_logger()
    return paths
