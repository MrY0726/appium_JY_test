from __future__ import annotations

import os
import time
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Generator, Optional, Tuple

from appium.webdriver.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.logger import get_logger

try:
    import allure
    from allure_commons.types import AttachmentType
except Exception:  # pragma: no cover
    allure = None
    AttachmentType = None

Locator = Tuple[str, str]
logger = get_logger()


class BasePage:
    """Page Object 基类：统一封装常用 UI 操作。

    设计目标：
    1) 让 Page 层代码更“像业务”——尽量少写 driver.find_element...
    2) 统一加入 Allure step（让报告可读）
    3) 支持“关键步骤截图”（用于排查问题，且不强制所有步骤都截图）

    说明：
    - 框架默认只在用例失败时自动截图（见 tests/conftest.py）
    - 如果你希望 click/input 这类关键动作也截图：
      - 运行时加参数：--step-screenshot
      - 或设置环境变量：ALLURE_STEP_SCREENSHOT=1
    """

    def __init__(self, driver: WebDriver, timeout: int = 15, *, step_screenshot: Optional[bool] = None):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)
        self._step_screenshot = step_screenshot
        logger.info(
            "初始化页面对象：page={}, timeout={}, step_screenshot={}",
            self.__class__.__name__,
            timeout,
            step_screenshot,
        )

    # ------------------------
    # Allure helpers
    # ------------------------

    def _is_allure_enabled(self) -> bool:
        return allure is not None and AttachmentType is not None

    def _truthy_env(self, key: str) -> bool:
        val = (os.getenv(key) or "").strip().lower()
        return val in {"1", "true", "yes", "y", "on"}

    def _want_step_screenshot(self, screenshot: Optional[bool]) -> bool:
        if screenshot is True:
            return True
        if screenshot is False:
            return False

        if self._step_screenshot is True:
            return True

        return self._truthy_env("ALLURE_STEP_SCREENSHOT")

    def _attach_png(self, png: bytes, name: str) -> None:
        if not self._is_allure_enabled():
            return
        try:
            allure.attach(png, name=name, attachment_type=AttachmentType.PNG)
        except Exception:
            # 附件失败不影响执行
            return

    def screenshot_png(self, name: str = "截图") -> Optional[bytes]:
        """截图并返回 png bytes；若失败返回 None。"""
        try:
            png = self.driver.get_screenshot_as_png()
        except Exception:
            return None

        self._attach_png(png, name=name)
        return png

    @contextmanager
    def step(self, title: str) -> Generator[None, None, None]:
        """统一的 step 包装：有 Allure 就进 Allure step，没有就当普通上下文。"""
        if self._is_allure_enabled():
            with allure.step(title):
                yield
        else:
            yield

    # ------------------------
    # Element helpers
    # ------------------------

    def find(self, locator: Locator, *, timeout: Optional[int] = None) -> WebElement:
        """等待元素出现并返回 WebElement（presence）。"""
        wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        logger.info("查找元素（presence）：page={}, locator={}, timeout={}", self.__class__.__name__, locator, timeout)
        return wait.until(EC.presence_of_element_located(locator))

    def find_visible(self, locator: Locator, *, timeout: Optional[int] = None) -> WebElement:
        """等待元素可见并返回 WebElement（visible）。"""
        wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        logger.info("查找元素（visible）：page={}, locator={}, timeout={}", self.__class__.__name__, locator, timeout)
        return wait.until(EC.visibility_of_element_located(locator))

    def finds(self, locator: Locator, *, timeout: Optional[int] = None) -> list[WebElement]:
        """等待至少一个元素出现后，返回匹配的全部元素。"""
        wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        logger.info("查找多个元素：page={}, locator={}", self.__class__.__name__, locator)
        wait.until(EC.presence_of_element_located(locator))
        return self.driver.find_elements(*locator)

    def wait_visible(self, locator: Locator, *, timeout: Optional[int] = None) -> WebElement:
        """显式等待元素可见。"""
        return self.find_visible(locator, timeout=timeout)

    def wait_gone(self, locator: Locator, *, timeout: Optional[int] = None) -> None:
        """显式等待元素从页面消失。"""
        wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        logger.info("等待元素消失：page={}, locator={}", self.__class__.__name__, locator)
        wait.until(EC.invisibility_of_element_located(locator))

    def exists(self, locator: Locator, *, timeout: int = 2) -> bool:
        """短等待判断元素是否存在，不抛异常。"""
        try:
            self.find_visible(locator, timeout=timeout)
            return True
        except Exception:
            return False

    def click_if_present(
        self,
        locator: Locator,
        *,
        step: Optional[str] = None,
        screenshot: Optional[bool] = None,
        timeout: int = 2,
    ) -> bool:
        """元素存在时点击，未出现则返回 False。"""
        if not self.exists(locator, timeout=timeout):
            logger.info("元素未出现，跳过点击：page={}, locator={}", self.__class__.__name__, locator)
            return False

        self.click(locator, step=step, screenshot=screenshot, timeout=timeout)
        return True

    # ------------------------
    # Core actions (with allure steps)
    # ------------------------

    def click(
        self,
        locator: Locator,
        *,
        step: Optional[str] = None,
        screenshot: Optional[bool] = None,
        timeout: Optional[int] = None,
    ) -> None:
        step_title = step or f"点击：{locator}"
        logger.info("执行点击：page={}, step={}, locator={}", self.__class__.__name__, step_title, locator)
        with self.step(step_title):
            el = self.find_visible(locator, timeout=timeout)
            el.click()
            if self._want_step_screenshot(screenshot):
                self.screenshot_png(name="step_after_click")

    def input_text(
        self,
        locator: Locator,
        text: str,
        *,
        clear: bool = True,
        step: Optional[str] = None,
        screenshot: Optional[bool] = None,
        timeout: Optional[int] = None,
    ) -> None:
        step_title = step or f"输入：{locator} -> {text}"
        logger.info("执行输入：page={}, step={}, locator={}, text={}", self.__class__.__name__, step_title, locator, text)
        with self.step(step_title):
            el = self.find_visible(locator, timeout=timeout)
            if clear:
                try:
                    el.clear()
                except Exception:
                    # 某些输入框 clear 可能不稳定，不影响继续 send_keys
                    pass
            el.send_keys(text)
            if self._want_step_screenshot(screenshot):
                self.screenshot_png(name="step_after_input")

    def type(self, locator: Locator, text: str, **kwargs) -> None:
        """input_text 的别名，符合 Page Object 惯用命名。"""
        return self.input_text(locator, text, **kwargs)

    def get_text(self, locator: Locator, *, step: Optional[str] = None, timeout: Optional[int] = None) -> str:
        step_title = step or f"获取文本：{locator}"
        logger.info("获取文本：page={}, step={}, locator={}", self.__class__.__name__, step_title, locator)
        with self.step(step_title):
            el = self.find_visible(locator, timeout=timeout)
            return el.text

    def assert_exists(self, locator: Locator, *, step: Optional[str] = None, timeout: Optional[int] = None) -> None:
        step_title = step or f"断言元素存在：{locator}"
        logger.info("断言元素存在：page={}, step={}, locator={}", self.__class__.__name__, step_title, locator)
        with self.step(step_title):
            _ = self.find(locator, timeout=timeout)

    # ------------------------
    # 文件产物（截图 + page source）
    # ------------------------

    def _artifact_dir(self, sub: str) -> Path:
        """返回 artifacts 子目录，不存在则创建。"""
        d = Path(__file__).resolve().parents[1] / "artifacts" / sub
        d.mkdir(parents=True, exist_ok=True)
        return d

    def screenshot(self, name: Optional[str] = None) -> Optional[str]:
        """截图并保存到 artifacts/screenshots/，返回文件路径；失败返回 None。"""
        try:
            png = self.driver.get_screenshot_as_png()
        except Exception:
            return None
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        fname = f"{name or 'screenshot'}_{ts}.png"
        path = self._artifact_dir("screenshots") / fname
        path.write_bytes(png)
        logger.info("截图已保存：{}", path)
        return str(path)

    def dump_page_source(self, name: Optional[str] = None) -> Optional[str]:
        """保存 page source XML 到 artifacts/page_source/，返回文件路径；失败返回 None。"""
        try:
            src = self.driver.page_source
        except Exception:
            return None
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        fname = f"{name or 'page_source'}_{ts}.xml"
        path = self._artifact_dir("page_source") / fname
        path.write_text(src, encoding="utf-8")
        logger.info("page source 已保存：{}", path)
        return str(path)

    def dismiss_known_popups(self, *, context: str = "") -> int:
        from .jianying_popup_handler import JianYingPopupHandler

        handler = JianYingPopupHandler(self.driver, step_screenshot=self._step_screenshot)
        return handler.dismiss_known_popups(context=context)

    def pause(self, seconds: float, *, step: Optional[str] = None) -> None:
        """用于页面切换后的短暂过渡等待。"""
        step_title = step or f"等待 {seconds} 秒"
        logger.info("执行等待：page={}, step={}, seconds={}", self.__class__.__name__, step_title, seconds)
        with self.step(step_title):
            time.sleep(seconds)
