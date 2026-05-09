from __future__ import annotations

from typing import Any, Optional

from appium import webdriver
from appium.options.android import UiAutomator2Options

from utils.config_loader import AppiumConfig
from utils.logger import get_logger

logger = get_logger()

_KNOWN_KEYS = {"platformName", "automationName", "deviceName", "udid", "app", "appPackage", "appActivity"}


def _to_bool(val: Any) -> Any:
    if isinstance(val, bool):
        return val
    if isinstance(val, str):
        if val.lower() in {"true", "1", "yes", "y"}:
            return True
        if val.lower() in {"false", "0", "no", "n"}:
            return False
    return val


def build_android_options(cfg: AppiumConfig) -> UiAutomator2Options:
    raw = cfg.raw

    options = UiAutomator2Options()
    options.platform_name = raw.get("platformName", "Android")
    options.automation_name = raw.get("automationName", "UiAutomator2")
    options.device_name = raw.get("deviceName", "Android Emulator")

    udid = raw.get("udid")
    if udid:
        options.udid = str(udid)

    apk_path = (raw.get("app") or "").strip()
    app_package = (raw.get("appPackage") or "").strip()
    app_activity = (raw.get("appActivity") or "").strip()

    if apk_path:
        options.app = apk_path
    else:
        if app_package:
            options.set_capability("appium:appPackage", app_package)
        if app_activity:
            options.set_capability("appium:appActivity", app_activity)

    for k, v in raw.items():
        if k not in _KNOWN_KEYS:
            options.set_capability(f"appium:{k}", _to_bool(v))

    return options


def create_driver(cfg: AppiumConfig) -> webdriver.Remote:
    options = build_android_options(cfg)
    capabilities = options.to_capabilities()
    logger.info(
        "开始创建 Appium Driver，server_url={}, deviceName={}, appPackage={}, appActivity={}",
        cfg.appium_server_url,
        capabilities.get("appium:deviceName"),
        capabilities.get("appium:appPackage"),
        capabilities.get("appium:appActivity"),
    )
    driver = webdriver.Remote(command_executor=cfg.appium_server_url, options=options)
    logger.info("Appium Driver 创建成功，session_id={}", driver.session_id)
    return driver


def quit_driver(driver: Optional[webdriver.Remote]) -> None:
    if driver is None:
        logger.warning("driver 为空，跳过 quit")
        return
    try:
        logger.info("开始关闭 Appium Driver，session_id={}", getattr(driver, "session_id", None))
        driver.quit()
        logger.info("Appium Driver 已关闭")
    except Exception:
        logger.exception("关闭 Appium Driver 失败")
        pass
