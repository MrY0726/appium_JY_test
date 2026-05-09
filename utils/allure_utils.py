from __future__ import annotations

from pathlib import Path
from typing import Optional

try:
    import allure
    from allure_commons.types import AttachmentType
except Exception:  # pragma: no cover
    allure = None
    AttachmentType = None

from utils.logger import get_logger

logger = get_logger()


def attach_screenshot(png: bytes, name: str = "截图") -> None:
    if allure is None:
        return
    try:
        allure.attach(png, name=name, attachment_type=AttachmentType.PNG)
    except Exception:
        pass


def attach_page_source(xml: str, name: str = "page_source") -> None:
    if allure is None:
        return
    try:
        allure.attach(xml, name=name, attachment_type=AttachmentType.XML)
    except Exception:
        pass


def attach_text(content: str, name: str = "日志") -> None:
    if allure is None:
        return
    try:
        allure.attach(content, name=name, attachment_type=AttachmentType.TEXT)
    except Exception:
        pass


def attach_file(path: str | Path, name: Optional[str] = None) -> None:
    if allure is None:
        return
    p = Path(path)
    if not p.exists():
        logger.warning("附件文件不存在：{}", p)
        return
    try:
        allure.attach.file(str(p), name=name or p.name, attachment_type=None)
    except Exception:
        pass
