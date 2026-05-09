from __future__ import annotations

from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage, Locator
from utils.logger import get_logger

logger = get_logger()


class JianYingPopupHandler(BasePage):
    """剪映常见弹窗处理器。

    处理范围：
    - 剪映首启引导、活动弹窗
    - Android 常见权限弹窗
    - 常见关闭/跳过类按钮
    """

    COMMON_POPUPS: list[tuple[str, Locator]] = [
        ("点击同意", (AppiumBy.XPATH, '//*[@text="同意"]')),
        ("点击同意并继续", (AppiumBy.XPATH, '//*[@text="同意并继续"]')),
        ("点击允许", (AppiumBy.XPATH, '//*[@text="允许"]')),
        ("点击始终允许", (AppiumBy.XPATH, '//*[@text="始终允许"]')),
        ("点击仅使用期间允许", (AppiumBy.XPATH, '//*[@text="仅使用期间允许"]')),
        ("点击使用时允许", (AppiumBy.XPATH, '//*[@text="使用时允许"]')),
        ("点击跳过", (AppiumBy.XPATH, '//*[@text="跳过"]')),
        ("点击暂不", (AppiumBy.XPATH, '//*[@text="暂不"]')),
        ("点击稍后再说", (AppiumBy.XPATH, '//*[@text="稍后再说"]')),
        ("点击以后再说", (AppiumBy.XPATH, '//*[@text="以后再说"]')),
        ("点击我知道了", (AppiumBy.XPATH, '//*[@text="我知道了"]')),
        ("点击知道了", (AppiumBy.XPATH, '//*[@text="知道了"]')),
        ("点击关闭", (AppiumBy.XPATH, '//*[@text="关闭"]')),
        ("点击取消", (AppiumBy.XPATH, '//*[@text="取消"]')),
        ("点击关闭图标", (AppiumBy.ACCESSIBILITY_ID, "关闭")),
        ("点击跳过图标", (AppiumBy.ACCESSIBILITY_ID, "跳过")),
        ("点击系统允许按钮", (AppiumBy.ID, "com.android.permissioncontroller:id/permission_allow_button")),
        (
            "点击系统使用中允许按钮",
            (AppiumBy.ID, "com.android.permissioncontroller:id/permission_allow_foreground_only_button"),
        ),
        ("点击旧版系统允许按钮", (AppiumBy.ID, "com.android.packageinstaller:id/permission_allow_button")),
    ]

    def _click_popup_if_present(self, locator: Locator, *, step: str) -> bool:
        elements = self.driver.find_elements(*locator)
        if not elements:
            return False

        logger.info("命中弹窗元素，step={}, locator={}", step, locator)
        with self.step(step):
            elements[0].click()
        return True

    def dismiss_known_popups(self, *, context: str = "", max_rounds: int = 3) -> int:
        handled_count = 0
        context_label = context or "当前页面"

        logger.info("开始处理剪映弹窗，context={}, max_rounds={}", context_label, max_rounds)
        for round_index in range(1, max_rounds + 1):
            round_handled = False
            for step_title, locator in self.COMMON_POPUPS:
                if self._click_popup_if_present(locator, step=f"{context_label}{step_title}"):
                    handled_count += 1
                    round_handled = True
                    logger.info(
                        "弹窗已处理，context={}, round={}, step={}, locator={}",
                        context_label,
                        round_index,
                        step_title,
                        locator,
                    )
                    break

            if not round_handled:
                logger.info("未发现可处理弹窗，context={}, round={}", context_label, round_index)
                break

        logger.info("弹窗处理完成，context={}, handled_count={}", context_label, handled_count)
        return handled_count
