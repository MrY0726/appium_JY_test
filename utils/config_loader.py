from __future__ import annotations

import os
import re
from collections.abc import MutableMapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

import yaml

_ENV_PATTERN = re.compile(r"\$\{([A-Z0-9_]+)(?::([^}]*))?\}")


def _expand_env(value: Any) -> Any:
    """递归展开 YAML 值中的 ${ENV:default} 占位符。"""
    if isinstance(value, str):

        def repl(match: re.Match[str]) -> str:
            key = match.group(1)
            default = match.group(2) if match.group(2) is not None else ""
            return os.getenv(key, default)

        return _ENV_PATTERN.sub(repl, value)

    if isinstance(value, list):
        return [_expand_env(v) for v in value]

    if isinstance(value, dict):
        return {k: _expand_env(v) for k, v in value.items()}

    return value


def _deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """递归合并两个字典，override 中的值覆盖 base。"""
    for key, value in override.items():
        if key in base and isinstance(base[key], MutableMapping) and isinstance(value, MutableMapping):
            _deep_merge(base[key], value)
        else:
            base[key] = value
    return base


@dataclass(frozen=True)
class AppiumConfig:
    appium_server_url: str
    raw: Dict[str, Any]


def load_config(config_path: str | Path) -> AppiumConfig:
    path = Path(config_path)

    if not path.exists():
        raise FileNotFoundError(f"配置路径不存在: {path}")

    if path.is_file():
        with path.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
    else:
        data: Dict[str, Any] = {}
        yaml_files = sorted(path.glob("*.yaml")) + sorted(path.glob("*.yml"))
        if not yaml_files:
            raise FileNotFoundError(f"配置目录下未找到 YAML 文件: {path}")
        for yf in yaml_files:
            with yf.open("r", encoding="utf-8") as f:
                part = yaml.safe_load(f) or {}
            _deep_merge(data, part)

    data = _expand_env(data)
    server_url = str(data.pop("appium_server_url", "http://127.0.0.1:4723"))
    return AppiumConfig(appium_server_url=server_url, raw=data)
