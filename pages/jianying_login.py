from __future__ import annotations

from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage
from pages.jianying_privacy_pages import ProfilePage


# ==================== Login Profile Page ====================
class LoginProfilePage(ProfilePage):
    """登录场景下的我的页面对象。"""

    LOGIN_NOW_TEXT = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("com.lemon.lv:id/profile_user_info_title").text("立即登录")',
    )

    def is_login_required(self) -> bool:
        return self.exists(self.LOGIN_NOW_TEXT, timeout=3)

    def assert_logged_in(self) -> None:
        assert not self.is_login_required(), '"我的"页面仍然出现"立即登录"，当前账号未登录成功'

    def open_login_if_needed(self) -> "JianYingAuthorizePage | None":
        if not self.is_login_required():
            return None

        self.click(self.LOGIN_NOW_TEXT, step='点击"立即登录"进入授权界面')
        authorize_page = JianYingAuthorizePage(self.driver, step_screenshot=self._step_screenshot)
        authorize_page.dismiss_known_popups(context='进入"登录授权"页面后')
        return authorize_page


# ==================== JianYing Authorize Page ====================
class JianYingAuthorizePage(BasePage):
    """剪映登录授权页面对象。"""

    AUTH_PAGE_MARKER = (
        AppiumBy.CLASS_NAME,
        "android.widget.ImageView",
    )
    AGREE_CHECKBOX = (
        AppiumBy.ID,
        "com.lemon.lv:id/cb_login_agree",
    )
    DOUYIN_LOGIN_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("com.lemon.lv:id/tv_login").text("抖音登录")',
    )

    def assert_loaded(self) -> None:
        self.assert_exists(self.AUTH_PAGE_MARKER, step='校验进入剪映授权界面')

    def continue_with_douyin(self) -> "DouYinPasswordLoginPage":
        self.click(self.AGREE_CHECKBOX, step='勾选剪映授权页已阅读并同意')
        self.click(self.DOUYIN_LOGIN_BUTTON, step='点击"抖音登录"按钮')
        login_page = DouYinPasswordLoginPage(self.driver, step_screenshot=self._step_screenshot)
        login_page.dismiss_known_popups(context='进入"抖音登录"页面后')
        return login_page


# ==================== DouYin Password Login Page ====================
class DouYinPasswordLoginPage(BasePage):
    """抖音密码登录页面对象。"""

    PASSWORD_LOGIN_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("com.ss.android.ugc.aweme:id/q1b").text("密码登录").description("密码登录，按钮")',
    )
    USERNAME_INPUT = (
        AppiumBy.ID,
        "com.ss.android.ugc.aweme:id/uh7",
    )
    PASSWORD_INPUT = (
        AppiumBy.ID,
        "com.ss.android.ugc.aweme:id/t+c",
    )
    AGREE_CHECKBOX = (
        AppiumBy.ID,
        "com.ss.android.ugc.aweme:id/vxy",
    )
    LOGIN_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("com.ss.android.ugc.aweme:id/login").text("登录")',
    )

    def login_with_password(self, username: str, password: str) -> None:
        self.click(self.PASSWORD_LOGIN_BUTTON, step='点击"密码登录"按钮')
        self.input_text(self.USERNAME_INPUT, username, step='输入抖音账号')
        self.input_text(self.PASSWORD_INPUT, password, step='输入抖音密码')
        self.click(self.AGREE_CHECKBOX, step='勾选抖音登录页已阅读并同意')
        self.click(self.LOGIN_BUTTON, step='点击抖音登录页"登录"按钮')
